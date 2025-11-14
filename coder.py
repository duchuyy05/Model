import subprocess
import os
import sys

def get_venv_python_executable():
    """
    Tìm đường dẫn đến python.exe trong thư mục Scripts của môi trường ảo hiện tại.
    Điều này giúp đảm bảo đúng trình thông dịch Python được sử dụng.
    """
    # sys.prefix thường trỏ đến thư mục gốc của venv khi venv được kích hoạt.
    # Ví dụ: C:\venv\prj\2025_UET_DL\venv
    venv_base = sys.prefix 
    
    # Python executable thường nằm trong venv/Scripts/python.exe trên Windows
    venv_python = os.path.join(venv_base, "Scripts", "python.exe")
    
    # Kiểm tra xem đường dẫn này có tồn tại và là một file hợp lệ không
    if os.path.isfile(venv_python):
        return venv_python
    
    # Nếu không tìm thấy, có thể môi trường ảo không được kích hoạt, hoặc cấu trúc khác
    # Trả về sys.executable hiện tại (có thể là Anaconda hoặc Python hệ thống)
    # và để các hàm gọi xử lý lỗi nếu không tìm thấy module.
    return sys.executable


def generate_solutions_automatically(base_problems_dir, script_name="uet_coder.py", start_problem=1, end_problem=15):
    """
    Tự động sinh code cho các bài toán từ start_problem đến end_problem,
    lưu mỗi solution vào cùng thư mục với problem.

    Args:
        base_problems_dir (str): Đường dẫn cơ sở đến thư mục chứa các thư mục problemXX.
        script_name (str): Tên của script chính để sinh code (mặc định là "uet_coder.py").
        start_problem (int): Số thứ tự bài toán bắt đầu.
        end_problem (int): Số thứ tự bài toán kết thúc.
    """
    
    # Lấy đường dẫn chính xác đến python.exe của môi trường ảo
    # Đây là Python mà chúng ta muốn uet_coder.py sử dụng
    python_executable = get_venv_python_executable()

    if not os.path.exists(python_executable):
        print(f"LỖI: Không tìm thấy trình thông dịch Python hợp lệ tại '{python_executable}'.")
        print(f"Có thể môi trường ảo chưa được kích hoạt đúng cách hoặc cấu trúc thư mục không chuẩn.")
        print(f"Đang cố gắng tiếp tục với Python hiện tại ({sys.executable}), nhưng có thể gặp lỗi Missing Module.")
        python_executable = sys.executable # Fallback

    # Đảm bảo đường dẫn đến uet_coder.py là tuyệt đối
    # Điều này cần thiết để subprocess.run luôn tìm thấy nó, bất kể CWD
    if not os.path.isabs(script_name):
        # Giả sử uet_coder.py nằm trong thư mục cha của base_problems_dir
        # ví dụ: C:\venv\prj\2025_UET_DL\uet_coder.py
        full_script_path = os.path.abspath(os.path.join(os.path.dirname(base_problems_dir), script_name))
    else:
        full_script_path = script_name

    if not os.path.exists(full_script_path):
        print(f"Lỗi: Không tìm thấy script sinh mã tại '{full_script_path}'. Vui lòng kiểm tra lại đường dẫn.")
        return

    print(f"Bắt đầu quá trình sinh code tự động từ Problem{start_problem:02d}.md đến Problem{end_problem:02d}.md")
    print(f"Các solution sẽ được lưu trong các thư mục con của: {base_problems_dir}")
    print(f"Sử dụng trình thông dịch Python: {python_executable}")
    print(f"Sử dụng script sinh mã: {full_script_path}")
    print("-" * 50)

    results = []

    for i in range(start_problem, end_problem + 1):
        problem_folder_name = f"problem{i:02d}"
        current_problem_dir = os.path.join(base_problems_dir, problem_folder_name)
        problem_md_path = os.path.join(current_problem_dir, f"problem{i:02d}.md")
        output_file_path = os.path.join(current_problem_dir, f"Solution{i}.py") # Sửa tên file solution

        if not os.path.isdir(current_problem_dir):
            print(f"Cảnh báo: Không tìm thấy thư mục '{current_problem_dir}'. Bỏ qua.")
            results.append((problem_folder_name, "Không tìm thấy Thư mục"))
            continue
        if not os.path.exists(problem_md_path):
            print(f"Cảnh báo: Không tìm thấy file problem '{problem_md_path}'. Bỏ qua '{problem_folder_name}'.")
            results.append((problem_folder_name, "Không tìm thấy Problem MD"))
            continue

        print(f"\n----- Đang xử lý: {problem_folder_name} -----")
        command = [
            python_executable,     # Dùng Python của venv
            full_script_path,      # Đường dẫn tuyệt đối đến uet_coder.py
            "--problem", problem_md_path,
            "--output", output_file_path
        ]

        try:
            # Thêm environment=os.environ.copy() để subprocess kế thừa biến môi trường
            # bao gồm PATH đã được kích hoạt venv, nếu có.
            # Điều này giúp giảm thiểu khả năng Anaconda chen vào.
            result = subprocess.run(command, capture_output=True, text=True, check=False, encoding='utf-8', env=os.environ.copy())
            
            # Chỉ in STDOUT/STDERR nếu có lỗi hoặc để debug
            if result.returncode != 0:
                print(f"LỖI khi sinh code cho {problem_md_path}:")
                print(f"Lệnh: {' '.join(result.args)}") # result.args là lệnh được chạy
                print(f"Mã lỗi: {result.returncode}")
                if result.stdout: print("STDOUT:\n", result.stdout)
                if result.stderr: print("STDERR:\n", result.stderr)
                status = "FAILED"
            else:
                status = "SUCCESS"
            
            results.append((problem_folder_name, status))
            if status == "SUCCESS":
                 print(f"Sinh code thành công cho {problem_md_path}. Kết quả được lưu tại {output_file_path}")

        except FileNotFoundError:
            status = "FAILED (Lỗi thực thi: Python/Script không tìm thấy)"
            results.append((problem_folder_name, status))
            print(f"\nLỖI: {status} cho {problem_folder_name}")
        except Exception as e:
            status = f"FAILED (Exception: {e})"
            results.append((problem_folder_name, status))
            print(f"\nLỖI: {status} cho {problem_folder_name}")
            
        print("-" * 50)



if __name__ == "__main__":
    # ĐẶT ĐƯỜNG DẪN CƠ SỞ ĐẾN THƯ MỤC 'problems' CỦA BẠN TẠI ĐÂY
    base_problems_directory = r"C:\venv\prj\2025_UET_DL\problems" 
    
    # ĐƯỜNG DẪN ĐẾN SCRIPT uet_coder.py
    # Giả định uet_coder.py nằm trong thư mục cha của base_problems_directory
    # (C:\venv\prj\2025_UET_DL\uet_coder.py)
    # Nếu nó ở nơi khác, hãy chỉnh sửa dòng này:
    uet_coder_script_path = os.path.join(os.path.dirname(base_problems_directory), "uet_coder.py")

    generate_solutions_automatically(
        base_problems_dir=base_problems_directory,
        script_name=uet_coder_script_path,
        start_problem=1,
        end_problem=15
    )