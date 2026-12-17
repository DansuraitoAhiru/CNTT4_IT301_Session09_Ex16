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
# print(decode_v1("L3[R]11[3[LU]]"))


def decode_v2(commands):
    """Cùng kết quả với decode_v1, cài theo giải pháp thứ hai."""
    if not isinstance(commands, str):
        raise ValueError("Chuỗi lệnh không hợp lệ")
    stack = [] # lưu chuỗi trc ngược và số lần lặp
    current = ""  # lưu chuỗi đang giải nén
    number = 0
    has_number = False  # dùng để biết chương trình có vừa đọc được một số hay không

    for char in commands:
        if char.isdigit():
            number = number * 10 + int(char)
            has_number = True  # tb đang xét số đây
        elif char == "[":   # bắt đầu 1 nhóm mới
            if not has_number or number == 0:  # ngoặc mở phải có số dương đằng trc, ko thì vứt
                raise ValueError("Chuỗi lệnh không hợp lệ")
            stack.append((current, number))   # lưu chuỗi hiện tại và số lần lặp

            current = ""   # h bắt đầu lưu nd bên trong ngoặc
            number = 0  # đặt lại số lần lặp để chuẩn bị đọc nhóm tiếp theo
            has_number = False  # đánh dấu đã xử lý xong 1 chuỗi chữ số

        elif char == "]":   # nghĩa là nhóm hiện tạo đã hết
            if not stack or has_number:
                raise ValueError("Chuỗi lệnh không hợp lệ")
            previous, repeat = stack.pop()  # lấy ra chuỗi trc ngoặc và số lần lặp
            current = previous + current * repeat   # ghép chuỗi chữ số đã lặp

        elif char in "LRUD":
            if has_number:   # xem có số đứng trc chữ ko vd 12L thì ko hợp lệ
                raise ValueError("Chuỗi lệnh không hợp lệ")
            current += char # gắn chuỗi lại
        else:   # nếu ký tự ngoài LRUD thì cũng cool
            raise ValueError("Chuỗi lệnh không hợp lệ")

    if stack or has_number:   # nếu stack còn pt thì nghĩa là vẫn còn ngoặc, và còn số thì sau [] thì là sai
        raise ValueError("Chuỗi lệnh không hợp lệ")
    return current  # trả  về chuỗi đã giải nén
# print(decode_v2("L3[R]11[3[LU]]"))


def route_message(commands):
    """Thông báo cho bảng điều khiển robot, dùng giải pháp đã chọn."""
    try:
        result = decode_v2(commands)
    except ValueError:
        return "Từ chối: Chuỗi lệnh không hợp lệ"
    total = len(result)   # đếm số lượng LRUD sau khi giải
    if total > 12:   # nếu dài hơn 12 ký tự thì chỉ hiển thị 12 ký tự đầu
        display = result[:12] + "..."
    else:
        display = result  # ko thì show ra hết
    return f"{total} bước: {display}"
# print(route_message("L2[R]11[3[L]]"))


if __name__ == "__main__":
    for cmd in ("3[R]U", "2[L3[R]]D", "10[U]", "R2[]L", "3[R", "2]R", "0[R]", "2[x]"):
        print(f"{cmd!r:12} -> {route_message(cmd)}")
    print("Lồng 3.000 tầng:", route_message("1[" * 3000 + "R" + "]" * 3000))
