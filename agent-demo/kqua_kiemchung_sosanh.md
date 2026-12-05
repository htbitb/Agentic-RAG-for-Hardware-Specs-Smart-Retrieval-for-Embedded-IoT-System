---

### Đánh giá thực nghiệm: Agentic RAG so với Generic LLMs trong sinh mã điều khiển phần cứng

Trong bài toán cấu hình ngoại vi cấp thấp, điển hình với truy vấn:

*`"config pwm for internal led of esp32 with 70% duty cycle"`* (LED onboard nối GPIO2 trên bo ESP32 DevKit)

hệ thống **Agentic RAG** và các mô hình **Generic LLM** thể hiện hai trường phái tiếp cận hoàn toàn khác nhau về độ chính xác phần cứng, tính trừu tượng của mã nguồn và độ phụ thuộc hệ thống.

#### Bảng so sánh tổng hợp

| Tiêu chí | Generic LLMs (Zero-shot / Chat-based) | Hệ thống Agentic RAG (Phần cứng thực tế) |
| --- | --- | --- |
| **Mức độ trừu tượng** | Thư viện bậc cao (Arduino core, ESP-IDF HAL/Driver API). | Bare-metal (Truy cập trực tiếp thanh ghi, Memory-Mapped I/O). |
| **Độ bám sát phần cứng** | Dựa trên dữ liệu học cũ; dễ sinh ảo giác (hallucination) về tên thanh ghi, offset hoặc bitmask. | Dẫn xuất trực tiếp từ datasheet / Technical Reference Manual (TRM) của ESP32. |
| **Phân mảnh SDK** | Dễ lẫn lộn API giữa các phiên bản (ví dụ: API `ledc` của ESP-IDF v4.x khác v5.x; Arduino ESP32 v2.x khác v3.x). | Độc lập hoàn toàn với phiên bản SDK nhờ thao tác trực tiếp trên base address và offset phần cứng. |
| **Tính toán thông số** | Thường ước lượng hoặc dùng hàm bọc; khó đảm bảo clock divider / counter resolution tối ưu. | Agent tự động trích xuất công thức từ spec và tính toán chính xác chu kỳ timer, duty threshold. |
| **Kích thước nhị phân & Overhead** | Tốn dung lượng Flash/SRAM do kéo theo toàn bộ driver và dependency của framework. | Mã nguồn tinh gọn tối đa, không phát sinh overhead trừu tượng, tối ưu cho firmware thời gian thực. |

---

#### Phân tích chi tiết

##### 1. Khả năng ánh xạ thanh ghi và triệt tiêu ảo giác (Hardware Grounding vs. Hallucination)

* **Generic LLMs:** Khi được yêu cầu sinh mã, các mô hình ngôn ngữ thông thường có xu hướng chọn giải pháp an toàn trong tập dữ liệu phổ biến nhất: gọi hàm thư viện (như `ledcSetup()`, `ledcAttachPin()` hoặc `ledc_timer_config()`). Nếu người dùng ép buộc viết dạng thanh ghi, mô hình dễ bị nhầm lẫn giữa các biến thể trong họ ESP32 (ví dụ: số lượng kênh LEDC tốc độ cao/thấp, offset của `LEDC_HSCH0_CONF0_REG`, hoặc việc định tuyến tín hiệu qua GPIO Matrix).
* **Agentic RAG:** Hệ thống định tuyến agent truy xuất trực tiếp các trường dữ liệu thực tế từ tài liệu kỹ thuật ESP32 TRM:
* Xác định đúng Base Address của LEDC controller (`0x3FF59000`).
* Cấu hình chính xác `LEDC_HSTIMER0_CONF_REG` (`0x3FF59140`: chọn nguồn `APB_CLK` 80 MHz, clock divider dạng `A + B/256`, số bit phân giải timer).
* Định tuyến đúng tín hiệu `ledc_hs_sig_out0` (signal 71) đến pad vật lý `GPIO2` thông qua GPIO Matrix (`GPIO_FUNC2_OUT_SEL_CFG_REG`, `0x3FF44538`).



##### 2. Độ chính xác trong suy luận toán học và logic phần cứng

Để đạt được mức chu kỳ làm việc 70% trên kiến trúc bare-metal, hệ thống không thể chỉ gán một giá trị phần trăm tượng trưng:

* Trong lần chạy demo, agent chọn tần số 5 kHz và độ phân giải 13-bit (dải đếm $2^{13} = 8192$), từ đó tính hệ số chia $80\,\text{MHz} / (5\,\text{kHz} \times 8192) = 1{,}953125$ (`LEDC_CLK_DIV_NUM_HSTIMER0 = (1 << 8) | 244 = 500`). Giá trị thanh ghi `duty` được thiết lập ở mức:

$$\text{Duty\_val} = \lfloor 8192 \times 0.7 \rfloor = 5734 \;(\approx 69{,}995\%),\quad \texttt{LEDC\_HSCH0\_DUTY\_REG} = 5734 \ll 4 = \texttt{0x00016660}$$


* Generic LLM thường bỏ qua bước đồng bộ thanh ghi (chốt giá trị duty thông qua bit `LEDC_DUTY_START_HSCH0` trong `LEDC_HSCH0_CONF1_REG`) hoặc không liên kết giữa độ phân giải timer đã chọn với giá trị nạp vào trường bit duty.
* Agentic RAG thực hiện quy trình tuần tự: trích xuất ràng buộc bit $\rightarrow$ agent tính toán giá trị logic $\rightarrow$ tạo code thao tác bitmask (`|=`, `&= ~`) chuẩn xác theo spec.

##### 3. Giá trị thực tiễn đối với kỹ nghệ phần mềm nhúng

Việc sinh mã bare-metal chuẩn xác chứng minh hệ thống Agentic RAG có khả năng thay thế quy trình đọc - tra cứu datasheet thủ công của kỹ sư nhúng:

* **Tối ưu hóa tài nguyên:** Mã bare-metal loại bỏ các tầng abstraction không cần thiết, rất quan trọng đối với các hệ thống nhúng đòi hỏi khởi động nhanh, tiết kiệm điện năng hoặc kiểm soát độ trễ từng chu kỳ xung clock.
* **Tính độc lập:** Mã nguồn chạy trực tiếp trên thanh ghi không bị ảnh hưởng khi các nhà cung cấp chip thay đổi hoặc deprecate cấu trúc thư viện trong các bản cập nhật SDK mới.