import subprocess
import os
import sys 

def run_all_problems_with_marker(base_dir, marker_script="uet_marker.py"):
    """
    Tự động chạy uet_marker.py cho tất cả các bài toán từ problem01 đến problem15.
    In ra output đầy đủ của uet_marker.py và một báo cáo tổng kết gọn gàng.

    Args:
        base_dir (str): Đường dẫn đến thư mục gốc chứa các thư mục problemXX.
        marker_script (str): Tên của script marker.
    """
    results = []

    # Giả sử uet_marker.py nằm trong thư mục cha của base_dir (C:\venv\prj\2025_UET_DL)
    # marker_script_path = os.path.join(os.path.dirname(base_dir), marker_script)
    # Cần đảm bảo đường dẫn này đúng. Nếu uet_marker.py nằm ở C:\venv\prj\2025_UET_DL\uet_marker.py
    # thì bạn có thể truyền thẳng đường dẫn đó hoặc tính toán lại.
    # Để an toàn, chúng ta sẽ làm như trong script trước đó: truyền đường dẫn đầy đủ.
    # Tuy nhiên, nếu bạn chạy script này từ C:\venv\prj\2025_UET_DL thì os.path.dirname(base_dir) là đúng.
    # Giả sử uet_marker.py nằm ở C:\venv\prj\2025_UET_DL\uet_marker.py
    # và base_dir = C:\venv\prj\2025_UET_DL\problems
    # thì os.path.dirname(base_dir) = C:\venv\prj\2025_UET_DL
    marker_script_path = os.path.join(os.path.dirname(base_dir), marker_script)


    if not os.path.exists(marker_script_path):
        print(f"Lỗi: Không tìm thấy script marker tại '{marker_script_path}'. Vui lòng kiểm tra lại đường dẫn.")
        return

    print(f"Đang chạy uet_marker.py cho các bài toán từ problem01 đến problem15...\n")

    for i in range(1, 16): # Duyệt từ problem01 đến problem15
        problem_id = f"problem{i:02d}" # Tạo chuỗi "problem01", "problem02", ...
        problem_dir = os.path.join(base_dir, problem_id)

        if not os.path.isdir(problem_dir):
            print(f"Cảnh báo: Không tìm thấy thư mục '{problem_dir}'. Bỏ qua.")
            results.append((problem_id, "Không tìm thấy Thư mục"))
            continue

        # DÒNG CẦN SỬA ĐỔI: Thay đổi tên file solution
        # Từ: solution_file = os.path.join(problem_dir, f"Problem{i:02d}_Solution.py")
        # Thành:
        solution_file = os.path.join(problem_dir, f"Solution{i}.py") # <-- Đã sửa đổi
        
        test_file = os.path.join(problem_dir, f"test{i:02d}.json")

        if not os.path.exists(solution_file):
            print(f"Cảnh báo: Không tìm thấy file solution '{solution_file}'. Bỏ qua '{problem_id}'.")
            results.append((problem_id, "Không tìm thấy Solution"))
            continue
        if not os.path.exists(test_file):
            print(f"Cảnh báo: Không tìm thấy file test '{test_file}'. Bỏ qua '{problem_id}'.")
            results.append((problem_id, "Không tìm thấy Test Case"))
            continue

        print(f"\n----- Đang xử lý: {problem_id} -----")
        command = [
            sys.executable, # Sử dụng trình thông dịch Python đang chạy script này
            marker_script_path,
            "--source_code_file", solution_file,
            "--test_cases", test_file
        ]

        try:
            process = subprocess.run(command, text=True, check=False, encoding='utf-8')

            if process.returncode == 0:
                status = "COMPLETED (Kiểm tra chi tiết bên trên)"
            else:
                status = "FAILED (Lỗi khi chạy Marker)"
            results.append((problem_id, status))

        except FileNotFoundError:
            status = "FAILED (Lỗi môi trường Python/Marker)"
            results.append((problem_id, status))
            print(f"\nLỖI: {status} cho {problem_id}")
        except Exception as e:
            status = f"FAILED (Exception: {e})"
            results.append((problem_id, status))
            print(f"\nLỖI: {status} cho {problem_id}")

    

# --- Cách sử dụng ---
base_problems_directory = r"C:\venv\prj\2025_UET_DL\problems"

if __name__ == "__main__":
    run_all_problems_with_marker(base_problems_directory)