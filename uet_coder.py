import argparse
import os
import sys
import signal
import time
import platform
from typing import Optional
import re
import threading

try:
    import torch
    from transformers import AutoTokenizer, AutoModelForCausalLM
except Exception as e:
    print("Missing libraries. Please install transformers and torch.", file=sys.stderr)
    raise


# ---------- timeout helper ----------
class GenerationTimeout(Exception):
    pass

# Định nghĩa _timeout_handler chỉ nếu SIGALRM có sẵn (Unix-like systems)
if hasattr(signal, 'SIGALRM'):
    def _timeout_handler(signum, frame):
        raise GenerationTimeout("Generation timed out")


# ---------- prompt helpers ----------
PROMPT_TEMPLATE = (
    "### Instruction:\n{instruction}\n### Input:\n{input_data}\n### Output:\n"
)
CODE_FENCE_RE = re.compile(r"```(?:python)?\n(.*?)```", re.DOTALL | re.IGNORECASE)

def extract_code_from_text(text: str) -> str:
    # Lấy phần sau "### Output:"
    if "### Output:" in text:
        content_after_output = text.split("### Output:")[-1].strip()
    else:
        # Nếu không tìm thấy "### Output:", có thể toàn bộ text là đầu ra mong muốn
        content_after_output = text.strip()

    # 1. Ưu tiên tìm khối code fence đầu tiên
    m = CODE_FENCE_RE.search(content_after_output)
    if m:
        return m.group(1).strip()

    # 2. Nếu không có code fence, giả định toàn bộ nội dung sau Output: là code.
    # Loại bỏ các token đặc biệt có thể sót lại.
    clean_code = content_after_output.replace("<|endoftext|>", "").replace("<|im_end|>", "").strip()
    
    # Nếu có dòng print dùng để test, có thể xóa nó
    lines = clean_code.split('\n')
    if len(lines) > 1 and lines[-1].strip().startswith("print("):
        clean_code = "\n".join(lines[:-1]).strip()
    
    # Loại bỏ bất kỳ dấu ngoặc kép hoặc dấu phẩy dư thừa ở cuối nếu mô hình sinh ra
    if clean_code.endswith(('"', "'", ',')):
        clean_code = clean_code[:-1].strip()

    return clean_code


# ---------- main ----------
def main():
    parser = argparse.ArgumentParser()
    # Xác định thư mục của script để xây dựng các đường dẫn mặc định
    script_dir = os.path.dirname(os.path.abspath(__file__))

    # Đường dẫn mặc định cho model
    default_model_relative_path = "qwen-finetuned-1.5B"
    default_model_path = os.path.join(script_dir, default_model_relative_path)

    # Đường dẫn mặc định cho thư mục chứa các bài toán
    default_problems_dir = os.path.join(script_dir, "problems")

    # Các đối số
    parser.add_argument("--problem", required=True, 
                        help="Problem identifier (e.g., 'problem01', 'Problem1.md') or full path to problem markdown file.")
    parser.add_argument("--output", required=True, help="Path to write generated Python code")
    parser.add_argument("--model", default=default_model_path, 
                        help=f"Local model folder (no internet). Defaults to '{default_model_relative_path}' relative to script.")
    parser.add_argument("--max_new_tokens", type=int, default=512, help="Max new tokens to generate")
    parser.add_argument("--timeout", type=int, default=110, help="Generation timeout in seconds (<=120)")
    parser.add_argument("--device", default=None, help="Device to use ('cuda' or 'cpu'). Auto-detect if omitted.")
    parser.add_argument("--temperature", type=float, default=0.7, help="Temperature for generation. 0.0 -> greedy.")
    args = parser.parse_args()

    # KHAI BÁO CÁC BIẾN CẦN THIẾT Ở ĐÂY
    problem_input = args.problem
    out_path = args.output # <--- Đảm bảo out_path được định nghĩa ở đây
    model_dir = args.model # <--- Đảm bảo model_dir được định nghĩa ở đây


    problem_md_path = ""

    # Ưu tiên 1: problem_input là đường dẫn file .md tuyệt đối hoặc tương đối hợp lệ từ thư mục hiện hành.
    if os.path.isfile(problem_input) and problem_input.endswith(".md"):
        problem_md_path = problem_input
    # Ưu tiên 2: problem_input là tên thư mục bài toán (vd: 'problem01').
    # Tìm problem.md HOẶC tên file .md bất kỳ bên trong thư mục đó.
    elif os.path.isdir(os.path.join(default_problems_dir, problem_input)):
        problem_folder_path = os.path.join(default_problems_dir, problem_input)
        
        # Lấy tất cả các file .md trong thư mục đó
        md_files_in_folder = [f for f in os.listdir(problem_folder_path) if f.endswith(".md")]
        if md_files_in_folder:
            # Ưu tiên 'problem.md' hoặc 'problem1.md' nếu tồn tại, nếu không thì lấy file .md đầu tiên
            if "problem.md" in md_files_in_folder:
                problem_md_path = os.path.join(problem_folder_path, "problem.md")
            elif "problem1.md" in md_files_in_folder: 
                problem_md_path = os.path.join(problem_folder_path, "problem1.md")
            else:
                problem_md_path = os.path.join(problem_folder_path, md_files_in_folder[0])

    # Ưu tiên 3: problem_input là tên file .md (vd: 'Problem1.md')
    # Tìm kiếm nó trong thư mục default_problems_dir hoặc các thư mục con cấp 1 của nó
    elif problem_input.endswith(".md"): 
        # Thử tìm trực tiếp trong default_problems_dir
        potential_path = os.path.join(default_problems_dir, problem_input)
        if os.path.isfile(potential_path):
            problem_md_path = potential_path
        else:
            # Thử tìm trong các thư mục con cấp 1 của default_problems_dir
            for subdir in os.listdir(default_problems_dir):
                subdir_path = os.path.join(default_problems_dir, subdir)
                if os.path.isdir(subdir_path):
                    potential_path_in_subdir = os.path.join(subdir_path, problem_input)
                    if os.path.isfile(potential_path_in_subdir):
                        problem_md_path = potential_path_in_subdir
                        break 
    
    # Nếu vẫn chưa tìm thấy, báo lỗi
    if not problem_md_path or not os.path.exists(problem_md_path):
        print(f"Error: Problem file '{problem_input}' not found.", file=sys.stderr)
        print(f"Attempted search paths (in order of priority):", file=sys.stderr)
        print(f"  1. Direct path/relative to script: '{problem_input}'", file=sys.stderr)
        print(f"  2. Within '{os.path.join(default_problems_dir, problem_input)}' folder (for any .md file)", file=sys.stderr)
        print(f"  3. Scanning '{default_problems_dir}' and its immediate subdirectories for '{problem_input}'", file=sys.stderr)
        sys.exit(2)
    # --- End Xử lý đường dẫn Problem ---


    # --- Kiểm tra đường dẫn Model ---
    # model_dir đã được định nghĩa ở trên
    if not os.path.isdir(model_dir):
        print(f"Model folder not found: {model_dir}", file=sys.stderr)
        # Gợi ý cho người dùng nếu model không tìm thấy
        if model_dir == default_model_path:
            print(f"Please ensure your model folder '{default_model_relative_path}' is located in the same directory as 'uet_coder.py', or specify its path using --model.", file=sys.stderr)
        sys.exit(2)
    # --- End Kiểm tra đường dẫn Model ---

    # read problem markdown
    with open(problem_md_path, "r", encoding="utf-8") as f:
        problem_md = f.read().strip()

    # Construct the prompt using the format from your Kaggle notebook's test function
    # The entire problem_md is treated as 'instruction'. 'input_data' is empty.
    prompt = PROMPT_TEMPLATE.format(instruction=problem_md, input_data="")

    # device
    if args.device:
        device = torch.device(args.device)
    else:
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}", file=sys.stderr)


    # load tokenizer + model (local)
    try:
        tokenizer = AutoTokenizer.from_pretrained(model_dir, local_files_only=True)
    except Exception as e:
        print(f"Tokenizer load error from {model_dir}: {e}", file=sys.stderr)
        sys.exit(3)

    try:
        # config.json indicates bfloat16, but RTX 1080 does not support bfloat16.
        # We will attempt to load in float16, then fallback to float32, as done in your Kaggle test code.
        kwargs = {"local_files_only": True}
        
        if device.type == "cuda":
            target_dtype_str = "float32" # Default to float32 for safety
            try:
                # Attempt float16 first for VRAM efficiency on older GPUs like RTX 1080
                kwargs["torch_dtype"] = torch.float16
                model = AutoModelForCausalLM.from_pretrained(model_dir, device_map="auto", **kwargs)
                target_dtype_str = "float16"
            except Exception as e_fp16:
                print(f"Warning: Failed to load with float16 ({e_fp16}). Falling back to float32.", file=sys.stderr)
                # Fallback to float32 if float16 fails
                kwargs["torch_dtype"] = torch.float32
                model = AutoModelForCausalLM.from_pretrained(model_dir, device_map="auto", **kwargs)
                target_dtype_str = "float32"
        else: # CPU
            kwargs["torch_dtype"] = torch.float32 # CPU typically prefers float32
            model = AutoModelForCausalLM.from_pretrained(model_dir, **kwargs)
            target_dtype_str = "float32 (CPU)"
            
        model.to(device) # Ensure model is on the selected device if device_map didn't fully handle it
        print(f"Model loaded successfully on {device} with explicit dtype: {target_dtype_str} (Original config dtype was bfloat16)", file=sys.stderr)

    except Exception as e:
        print(f"Model load error from {model_dir}: {e}", file=sys.stderr)
        sys.exit(4)

    # generation config
    gen_kwargs = dict(
        max_new_tokens=args.max_new_tokens,
        do_sample=(args.temperature > 0.0),
        temperature=args.temperature,
        top_p=0.9,
        eos_token_id=tokenizer.eos_token_id,
        # Đảm bảo pad_token_id khớp với eos_token_id nếu tokenizer không có pad_token riêng
        # Điều này giúp loại bỏ token padding khỏi đầu ra đã giải mã.
        pad_token_id=tokenizer.eos_token_id if tokenizer.pad_token_id is None else tokenizer.pad_token_id
    )
    if args.temperature == 0.0:
        gen_kwargs.pop("do_sample", None)
        gen_kwargs["temperature"] = 1.0 

    # tokenization
    inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=1024)
    inputs = {k: v.to(device) for k, v in inputs.items()}

    print(f"Prompt length: {inputs['input_ids'].shape[1]} tokens", file=sys.stderr)
    print(f"Starting generation with max_new_tokens={args.max_new_tokens}, temperature={args.temperature}...", file=sys.stderr)

    generated_text = None
    start_time = time.time()

    # ----- Timeout Setup (Cross-Platform) -----
    timeout_event = None
    timeout_thread = None
    old_handler = None # Để lưu handler cũ nếu dùng SIGALRM

    if hasattr(signal, 'SIGALRM') and platform.system() != "Windows":
        # Sử dụng SIGALRM cho Unix-like systems (Linux, macOS)
        old_handler = signal.signal(signal.SIGALRM, _timeout_handler)
        signal.alarm(args.timeout)
        print(f"Using SIGALRM for timeout on {platform.system()}", file=sys.stderr)
    else:
        # Sử dụng threading.Event cho Windows hoặc khi SIGALRM không khả dụng
        timeout_event = threading.Event()
        def set_timeout_thread():
            time.sleep(args.timeout)
            if not timeout_event.is_set(): # Chỉ set nếu chưa bị canceled
                timeout_event.set() # Báo hiệu đã hết thời gian
        timeout_thread = threading.Thread(target=set_timeout_thread)
        timeout_thread.daemon = True
        timeout_thread.start()
        print(f"Using threading.Event for timeout on {platform.system()}", file=sys.stderr)
    # ----- End Timeout Setup -----

    try:
        model.eval()
        # config.json has use_cache=false. We explicitly set it to True for faster generation.
        # This matches what you did in your Kaggle notebook's test function
        model.config.use_cache = True  

        with torch.no_grad():
            if device.type == "cuda" and target_dtype_str == "float16":
                 with torch.amp.autocast("cuda", dtype=torch.float16):
                    outputs = model.generate(**inputs, **gen_kwargs)
            else:
                outputs = model.generate(**inputs, **gen_kwargs)
        
        # Decode the output, skip_special_tokens=True as done in your generate_code function
        generated_text = tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        elapsed = time.time() - start_time
        
        # ----- Timeout Teardown and Check (Cross-Platform) -----
        if hasattr(signal, 'SIGALRM') and platform.system() != "Windows":
            signal.alarm(0) # Disable alarm for Unix-like systems
            signal.signal(signal.SIGALRM, old_handler) # Khôi phục handler cũ
        else: # For threading.Event
            if timeout_thread and timeout_thread.is_alive():
                pass # Event sẽ được kiểm tra sau khối try/except
        # ----- End Timeout Teardown and Check -----

    except GenerationTimeout: # Đây là exception sẽ được ném ra nếu SIGALRM kích hoạt
        print(f"Generation exceeded timeout {args.timeout}s; aborting due to SIGALRM.", file=sys.stderr)
        sys.exit(5)
    except Exception as e:
        print(f"Generation failed: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc(file=sys.stderr)
        # ----- Timeout Teardown (if SIGALRM was active) -----
        if hasattr(signal, 'SIGALRM') and platform.system() != "Windows" and old_handler:
            signal.alarm(0)
            signal.signal(signal.SIGALRM, old_handler)
        # ----- End Timeout Teardown -----
        sys.exit(6)
    
    # Check for threading timeout AFTER generation (and any exceptions)
    if (not hasattr(signal, 'SIGALRM') or platform.system() == "Windows") and timeout_event and timeout_event.is_set():
        print(f"Generation exceeded timeout {args.timeout}s; aborting due to threading timeout.", file=sys.stderr)
        sys.exit(5)

    print(f"Raw generated text (full): \n{generated_text}\n", file=sys.stderr)

    # extract code
    code = extract_code_from_text(generated_text)

    # Final cleanup: remove any remaining prompt elements or ChatML tags if they accidentally made it into the code.
    # This is a bit redundant given the prompt structure and extract_code_from_text,
    # but provides an extra layer of safety.
    clean_code = code
    # Remove the prompt parts that the model might echo (less likely with good fine-tuning, but safe)
    clean_code = clean_code.replace(PROMPT_TEMPLATE.format(instruction="", input_data=""), "").strip()
    clean_code = clean_code.replace("### Instruction:", "").strip()
    clean_code = clean_code.replace("### Input:", "").strip()
    clean_code = clean_code.replace("### Output:", "").strip()

    # Also remove any initial ```python or trailing ``` that might have been accidentally kept
    if clean_code.startswith("```python"):
        clean_code = clean_code[len("```python"):].strip()
    if clean_code.endswith("```"):
        clean_code = clean_code[:-len("```")].strip()
    if clean_code.endswith("<|endoftext|>"): # Remove potential end-of-text token if it's at the very end
        clean_code = clean_code[:-len("<|endoftext|>")].strip()
    if clean_code.endswith("<|im_end|>"): # Remove potential ChatML end token
        clean_code = clean_code[:-len("<|im_end|>")].strip()


    # Save code
    try:
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(clean_code + "\n") # Ensure a newline at the end of the file
    except Exception as e:
        print(f"Failed to write output file {out_path}: {e}", file=sys.stderr)
        sys.exit(7)

    print(f"✅ Generated code written to: {out_path}")
    print(f"Generation length: {len(generated_text)} chars. Time: {elapsed:.2f}s", file=sys.stderr)

if __name__ == "__main__": 
    main()