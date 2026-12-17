"""Giải nén chuỗi lệnh di chuyển cho robot xếp hàng trong kho Tiki."""

import timeit

def decode_v1(commands):
    """Chuỗi lệnh đầy đủ sau khi giải nén; k[...] nghĩa là lặp k lần phần trong ngoặc; sai cú pháp báo ValueError("Chuỗi lệnh không hợp lệ")."""
    if not isinstance(commands, str):   # kiểm tra đầu vào đúng dạng str
        raise ValueError("Chuỗi lệnh không hợp lệ")
    
    result = ""   # chuỗi lưu kết quả sau giải nén
    index = 0  # vị trí đang xét

    while index < len(commands):   # duyệt từ đầu đến hết
        char = commands[index]   # lấy ra lần lượt các ký tự

        if char in "LRUD":   # nếu ký tự lấy ra ăn các chữ trong chuỗi nì
            result += char  # thêm vào kết quả
            index += 1   
        elif char.isdigit():    # nếu là chữ số thì phải lưu lại để còn biết là chữ đó lặp mấy lần
            number = 0    # biến để biết số lần lặp

            while index < len(commands) and commands[index].isdigit():   # điều kiện này để đảm bảo đọc hết tất cả chuỗi vì nếu như lặp 10 thì nhỡ nó chỉ lưu 1 rồi 0 chứ ko phải 10
                number = number * 10 + int(commands[index])   # vd 125 nè, biến num = 0 và số đang đọc trong mảng là 1 => 0x10+1 = 1, rồi 2 với num = 1 => 1x10+2=12, 5 với mum = 12 => 12x10+5=125
                index += 1
            if number == 0 or index >= len(commands) or commands[index] != "[":   # sau số phải là dấu và số lần lặp phải > 0
                raise ValueError("Chuỗi lệnh không hợp lệ")
            
            start = index + 1  # Vị trí ngay sau dấu [
            depth = 1 # Đã gặp một dấu [ mở nhóm
            end = start   # Bắt đầu tìm từ vị trí start

            while end < len(commands) and depth > 0:  # đây vòng lặp để tìm ra dấu đóng
                if commands[end] == "[":
                    depth += 1   # số ngược chưa đóng tăng 1
                elif commands[end] == "]":
                    depth -= 1   # đóng rồi thì giảm
                end += 1   # chuyển sang ký tự tiếp
            if depth != 0: # nếu chưa tìm thấy dấu đóng
                raise ValueError("Chuỗi lệnh không hợp lệ")

            inner = decode_v1(commands[start:end-1])  # tiếp giải nén phần còn lại duyệt từ start cho đến end - 1 Vì end đang nằm ngay sau dấu ], nên phải trừ 1 để không lấy dấu đóng ngoặc
            result += inner * number  # lặp lại kết quả bên trong theo đúng num đã lưu
            index = end   # nhày qua toàn bộ nhóm ngoặc vừa xử lý
        elif char == "]":   # nếu ngoặc đóng bị thừa thì nghĩa là đang sai đề
            raise ValueError("Chuỗi lệnh không hợp lệ")
        else:   # Ký tự không thuộc L, R, U, D, chữ số hoặc ngoặc
            raise ValueError("Chuỗi lệnh không hợp lệ")
    return result  # trả về chuỗi đã giải nén

def decode_v2(commands):
    """Cùng kết quả với decode_v1, cài theo giải pháp thứ hai."""
     # Kiểm tra đầu vào phải là chuỗi.
    if not isinstance(commands, str):
        raise ValueError("Chuỗi lệnh không hợp lệ")

    stack = []          # Lưu chuỗi trước ngoặc và số lần lặp.
    current = ""        # Lưu phần chuỗi đang giải nén.
    number = 0          # Lưu số lần lặp đang đọc.
    has_number = False  # Đánh dấu đã đọc được chữ số hay chưa.

    # Duyệt lần lượt từng ký tự trong chuỗi.
    for char in commands:

        # Nếu gặp chữ số thì ghép vào số lần lặp.
        if char.isdigit():
            number = number * 10 + int(char)
            has_number = True

        # Nếu gặp ngoặc mở thì bắt đầu một nhóm mới.
        elif char == "[":

            # Ngoặc mở phải có số dương đứng trước.
            if not has_number or number == 0:
                raise ValueError("Chuỗi lệnh không hợp lệ")

            # Lưu chuỗi hiện tại và số lần lặp vào Stack.
            stack.append((current, number))

            # Bắt đầu lưu nội dung bên trong ngoặc.
            current = ""

            # Đặt lại số lần lặp để chuẩn bị đọc nhóm tiếp theo.
            number = 0

            # Đã xử lý xong số lần lặp.
            has_number = False

        # Nếu gặp ngoặc đóng thì kết thúc nhóm hiện tại.
        elif char == "]":

            # Phải có nhóm đang mở và không được còn số chưa xử lý.
            if not stack or has_number:
                raise ValueError("Chuỗi lệnh không hợp lệ")

            # Lấy chuỗi trước ngoặc và số lần lặp ra khỏi Stack.
            previous, repeat = stack.pop()

            # Ghép chuỗi trước ngoặc với phần bên trong đã nhân.
            current = previous + current * repeat

        # Nếu gặp lệnh di chuyển.
        elif char in "LRUD":

            # Không được có số đứng ngay trước lệnh di chuyển.
            if has_number:
                raise ValueError("Chuỗi lệnh không hợp lệ")

            # Thêm lệnh di chuyển vào chuỗi hiện tại.
            current += char

        # Nếu là ký tự không hợp lệ thì báo lỗi.
        else:
            raise ValueError("Chuỗi lệnh không hợp lệ")

    # Nếu Stack còn phần tử thì vẫn còn ngoặc chưa đóng.
    # Nếu còn số chưa xử lý thì cú pháp cũng không hợp lệ.
    if stack or has_number:
        raise ValueError("Chuỗi lệnh không hợp lệ")

    # Trả về chuỗi đã giải nén.
    return current


def route_message(commands):
    """Thông báo cho bảng điều khiển robot, dùng giải pháp đã chọn."""
     # Thử giải nén bằng V2 để xử lý được chuỗi lồng sâu.
    try:
        result = decode_v2(commands)

    # Nếu cú pháp sai thì trả về thông báo từ chối.
    except ValueError:
        return "Từ chối: Chuỗi lệnh không hợp lệ"

    # Đếm số lệnh sau khi giải nén.
    total = len(result)

    # Nếu dài hơn 12 ký tự thì chỉ hiển thị 12 ký tự đầu.
    if total > 12:
        display = result[:12] + "..."

    # Nếu không quá 12 ký tự thì hiển thị toàn bộ.
    else:
        display = result

    # Trả về thông báo gồm số bước và chuỗi lệnh.
    return f"{total} bước: {display}"


if __name__ == "__main__":
    for cmd in ("3[R]U", "2[L3[R]]D", "10[U]", "R2[]L", "3[R", "2]R", "0[R]", "2[x]"):
        print(f"{cmd!r:12} -> {route_message(cmd)}")
    print("Lồng 3.000 tầng:", route_message("1[" * 3000 + "R" + "]" * 3000))