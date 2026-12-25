# Đo lại AIME 2025 trên VAI-1.3 qua API

Chốt ngày 25/12/2026, trước lần gọi API đầu tiên. Đổi điều gì sau khi thấy kết quả thì ghi thêm ở cuối, không sửa phần trên.

## Câu hỏi

Paper ghi `AIME-25` 93,33, tức 28 trên 30 câu, không ghi số lượt chạy và config. Chạy cùng đề 10 lượt thì điểm dao động bao nhiêu, và 93,33 nằm ở đâu trong dải đó?

## Cách chạy

- Đề: `MathArena/aime_2025`, đủ 30 câu của hai đề I và II, giấy phép CC BY-NC-SA 4.0. Không chép đề vào repo hay bài.
- Model: `VAI-1.3` tại `https://viettelai.vn/model-as-a-service/v1`, đúng theo mã mẫu trên trang chi tiết model.
- Prompt: đề bài, rồi "Please reason step by step, and put your final answer within \boxed{}. The answer is an integer between 0 and 999 inclusive." Không có system prompt, không dùng tool.
- Cấu hình chính: `temperature=1.0`, `top_p=0.95`, theo khuyến nghị của NVIDIA cho Nemotron 3 Super, model nền của VAI-1.3. `max_tokens=128000`; API không nhận thì hạ xuống 64000.
- Cấu hình phụ, chạy khi còn credit: `temperature=0.7` như mã mẫu của Viettel, các tham số khác giữ nguyên.
- Suy luận: chạy thử với mặc định của API. Nếu mặc định không sinh phần suy luận thì bật `enable_thinking` cho cả hai cấu hình.
- Chạy thử 3 câu để ước tính credit. Kết quả chạy thử không tính vào điểm.

## Cách chấm

- Lấy số nguyên trong `\boxed{}` cuối cùng của câu trả lời, so với đáp án. Không có `\boxed{}` hoặc hết token thì tính sai, và báo riêng số câu đó.
- Lỗi mạng, 429, 5xx, stream đứt: gọi lại, không tính sai. Gọi lại sáu lần vẫn lỗi thì lượt đó không đủ 30 câu và không đưa vào điểm.
- Báo đủ mọi lượt: trung bình, thấp nhất, cao nhất, độ lệch chuẩn, số lần đúng của từng câu. Không chọn lượt đẹp hay lượt xấu.

## Giới hạn

- Chưa rõ bản đang bán qua API có đúng bản trong paper không: trang công khai dẫn tới `VAI-Legal-1.3.3`, API dùng tên `VAI-1.3`. Điểm lệch khỏi 93,33 vì thế không chứng minh paper sai.
- Đề AIME 2025 có trên mạng từ tháng 2/2025, nên có thể đã nằm trong dữ liệu huấn luyện. Phép đo này không tách được chuyện đó.
- API có thể chạy bản lượng tử hoá. Trang model không ghi.

## Bổ sung sau khi chạy thử, trước khi chạy đủ

Ghi ngày 25/12/2026, lúc mới chạy thử câu 1, 13, 14 và 15.

- API trả về tên model `hosted_vllm/VAI-Legal-1.3.3`, và mặc định có sinh phần suy luận. Giữ mặc định cho cả hai cấu hình.
- Một lần gọi kết thúc với `finish=stop` nhưng số token ra bằng 0, phần suy luận đứt giữa câu. Từ đây coi trường hợp đó là đứt đường truyền: gọi lại và đếm riêng. Trả lời kết thúc bình thường mà không có đáp án vẫn tính sai.
- Ở câu 13, 14 và 15, model chép đúng đề lúc đầu rồi về sau cho rằng đề thiếu số liệu, ở cả hai mức `temperature`. Để biết lỗi có nằm ở script hay đề không, thêm một lượt đối chứng: `DeepSeek-V4-Flash` trên cùng Model Hub, cùng script, cùng prompt, `temperature=1.0`, `top_p=0.95`, bật suy luận.

## Đổi số lượt vì credit

Ghi ngày 25/12/2026, khi lượt 1 đã có 17 câu (6 đúng, 11 sai) và tốn 2.890 credit.

- Mỗi lượt tốn chừng 5.000 credit, mười lượt là quá phần credit còn lại. Giảm cấu hình chính còn 5 lượt trong tối 25/12.
- Phần credit còn lại dành cho việc đo lại vào một ngày khác, ít nhất hai lượt với đúng cấu hình chính, để biết lỗi có kéo dài không. Cấu hình phụ `temperature=0.7` chỉ chạy nếu vẫn còn credit sau đó.

## Kết quả cấu hình chính

Ghi ngày 26/12/2026. Đo từ 21:07 ngày 25/12 tới 00:15 ngày 26/12, đủ 5 lượt; 5 câu của lượt 6 dở dang nằm trong file nhưng không tính.

- `VAI-1.3`: 7, 5, 5, 6 và 7 câu đúng trên 30, gộp 30/150, từng lượt từ 16,7% tới 23,3%. Khoảng Wilson gộp 14,4% tới 27,1% coi 150 câu là độc lập, trong khi đây là 30 câu lặp 5 lần, nên không dùng trong bài. 86 câu không có đáp số nguyên, 6 câu hết token. Dưới 5.000 token đúng 25/25, từ 5.000 trở lên đúng 5/125.
- `DeepSeek-V4-Flash`, một lượt đối chứng: 28/30. Dưới 5.000 token đúng 11/12, từ 5.000 trở lên đúng 17/18.
- Gọi lại 30 lần: 24 lần trong đợt rớt mạng ở máy đo lúc 23:05 tới 23:07, 2 lần proxy trả 502, 4 lần stream có `finish=stop` nhưng thiếu `usage`. Bốn câu của nhóm cuối (câu 9, 13, 20, 27) sai ở cả năm lượt, nên việc gọi lại không làm điểm thấp đi.
- Bộ tìm cụm "đề thiếu dữ kiện" trong `aime_dem_lai.py` bắt nhầm cả 3 câu của DeepSeek và 4 câu đúng của VAI-1.3, nên chỉ dùng để chọn câu đọc tay, không dùng làm số trong bài.

## Thêm đối chứng 5 lượt trên OpenRouter

Ghi ngày 26/12/2026, trước khi chạy đủ. Một lượt DeepSeek đặt cạnh 5 lượt VAI-1.3 thì chưa cân, nên chạy thêm 5 lượt.

- Model `deepseek/deepseek-v4-flash` trên OpenRouter, ghim nhà cung cấp `deepinfra/fp8`, không cho chuyển sang nơi khác. Cùng script, cùng prompt, `temperature=1.0`, `top_p=0.95`, trần 128.000 token, bật suy luận.
- Lượt trên Model Hub vẫn giữ: nó kiểm script, đề và chỗ bán. Năm lượt này đo độ dao động của DeepSeek, không nói gì về máy chủ của Viettel.

## Đổi chỗ chạy đối chứng

Ghi ngày 26/12/2026, lúc 0h40. Tài khoản OpenRouter hết tiền ở câu thứ 80 trên 150: xong lượt 1 và 2, lượt 3 mới được 20 câu. Bốn lượt còn thiếu chạy trên Model Hub, cùng chỗ bán với VAI-1.3, nối tiếp lượt đối chứng đầu để đủ 5 lượt. Cấu hình không đổi. Phần đã chạy trên OpenRouter giữ nguyên.

Sau đó tài khoản OpenRouter được nạp thêm, nên chạy nốt 70 câu còn thiếu ở đó. Hai nơi báo điểm riêng, mỗi nơi 5 lượt, không gộp. Từ lần chạy này script ghi thêm mã `id` mà API trả về.

Kết quả đối chứng: Model Hub 28, 29, 30, 29 và 30 câu đúng trên 30, OpenRouter 29, 29, 30, 29 và 29.
