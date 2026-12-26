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
- Bộ tìm cụm "đề thiếu dữ kiện" trong script đếm riêng, không nằm trong repo này, bắt nhầm cả 3 câu của DeepSeek và 4 câu đúng của VAI-1.3, nên chỉ dùng để chọn câu đọc tay, không dùng làm số trong bài.

## Thêm đối chứng 5 lượt trên OpenRouter

Ghi ngày 26/12/2026, trước khi chạy đủ. Một lượt DeepSeek đặt cạnh 5 lượt VAI-1.3 thì chưa cân, nên chạy thêm 5 lượt.

- Model `deepseek/deepseek-v4-flash` trên OpenRouter, ghim nhà cung cấp `deepinfra/fp8`, không cho chuyển sang nơi khác. Cùng script, cùng prompt, `temperature=1.0`, `top_p=0.95`, trần 128.000 token, bật suy luận.
- Lượt trên Model Hub vẫn giữ: nó kiểm script, đề và chỗ bán. Năm lượt này đo độ dao động của DeepSeek, không nói gì về máy chủ của Viettel.

## Đổi chỗ chạy đối chứng

Ghi ngày 26/12/2026, lúc 0h40. Tài khoản OpenRouter hết tiền ở câu thứ 80 trên 150: xong lượt 1 và 2, lượt 3 mới được 20 câu. Bốn lượt còn thiếu chạy trên Model Hub, cùng chỗ bán với VAI-1.3, nối tiếp lượt đối chứng đầu để đủ 5 lượt. Cấu hình không đổi. Phần đã chạy trên OpenRouter giữ nguyên.

Sau đó tài khoản OpenRouter được nạp thêm, nên chạy nốt 70 câu còn thiếu ở đó. Hai nơi báo điểm riêng, mỗi nơi 5 lượt, không gộp. Từ lần chạy này script ghi thêm mã `id` mà API trả về.

Kết quả đối chứng: Model Hub 28, 29, 30, 29 và 30 câu đúng trên 30, OpenRouter 29, 29, 30, 29 và 29.

## Kiểm lại xem có đo sai không

Ghi ngày 26/12/2026, trước khi chạy. Mỗi phép thử loại một chỗ người đo có thể sai.

- Mã mẫu trên trang bán của Viettel khác cấu hình chính ở ba chỗ: có system prompt `You are a helpful assistant.`, `temperature=0.7` và không gửi `top_p`, không stream. Chạy đúng kiểu đó trên 10 câu 2, 5, 7, 8, 9, 10, 11, 12, 13, 14, mười câu đầu trong 22 câu sai cả năm lượt. Nếu lỗi nằm ở cấu hình của người đo thì phải đúng chừng 9 câu.
- Model nền Nemotron 3 Super trên OpenRouter, nhà cung cấp `deepinfra/bf16/flex`, cấu hình chính, 5 lượt. Paper VAI-1.3 cho nó 80,00, NVIDIA công bố 90,21.
- `gpt-oss-120b` trên OpenRouter, nhà cung cấp `deepinfra/bf16`, cấu hình chính, trần 117.000 token vì nhà cung cấp giới hạn, 5 lượt. Paper VAI-1.3 cho nó 76,67. Hai model này nằm trong cùng bảng AIME-25 của paper, nên cho biết cách chấm này có ra số gần paper không.
- Trí nhớ: cho model tám cái tên kèm tám số ba chữ số, bắt đọc thêm chữ đệm rồi hỏi lại cả tám. Tắt suy luận để model không chép trước đáp số. Ba cỡ, mỗi cỡ 5 lần, chạy cùng bộ mã trên VAI-1.3 và model nền.
- Trí nhớ khi tự viết: như trên, thay chữ đệm bằng việc bắt model viết dãy số từ 1 tới N.

## Thay đổi trong lúc kiểm lại

Ghi ngày 26/12/2026.

- Phép thử tự viết dãy số bị bỏ: cả hai model phần lớn từ chối viết đủ dãy, nên nó không đo được trí nhớ khi viết dài. Không dùng số nào từ phép thử này.
- Mã mẫu: ba câu 2, 5 và 8 gọi không stream. Bảy câu còn lại gọi bằng stream, vì script lúc đó chỉ chờ tối đa 600 giây cho một câu trả lời, trong khi nửa số lần làm nhóm câu này lâu hơn mức đó. Mỗi dòng dữ liệu có trường `stream`.
- Đối chiếu với trang Logs trong tài khoản Viettel AI Model Hub: ghép từng câu trả lời với một dòng log theo số token vào, số token ra và giờ bắt đầu.
- Tên file, code và khoá dữ liệu trong repo đổi sang tiếng Anh. Nội dung các câu trả lời giữ nguyên.
- Nhà cung cấp `deepinfra/bf16/flex` cắt câu trả lời của Nemotron 3 Super ở 65.536 token, thấp hơn trần 128.000 mà script xin. Giữ nguyên kết quả, tính các lần bị cắt là sai theo đúng cách chấm đã chốt.
- Mã mẫu của Viettel ghi `max_tokens` là 1024. Phép thử giữ trần 128.000, vì 1024 token không đủ cho một bài AIME.
- Lúc dừng script cũ, ba lần gọi không stream của câu 7, 9 và 10 đang chạy dở. Log có những dòng không ứng với câu trả lời nào trong repo, một phần có thể là các lần đó chạy tiếp trên máy chủ.
- Lần gọi mã mẫu ở câu 9 do Qwen3-32B trả lời nốt, không phải VAI-1.3, nên không tính vào kết quả của VAI-1.3. Từ đó script ghi mọi tên model xuất hiện trong một câu trả lời, ở trường `models_seen`.
- Gói 60.000 credit hết khi đang chạy mã mẫu, nên câu 13 và 14 không có kết quả. VAI-1.3 trả lời 7 câu còn lại, đúng 1.

## Kết quả kiểm lại

- Nemotron 3 Super: 27, 27, 24, 26 và 23 câu đúng trên 30, gộp 127/150. Trong 23 lần sai có 21 lần bị cắt ở 65.536 token.
- `gpt-oss-120b`, mức suy luận mặc định của OpenRouter là `medium`: 27, 23, 26, 20 và 25, gộp 121/150, tức 80,7%. OpenAI công bố 80,0 cho mức này.
- Trí nhớ khi đọc: VAI-1.3 nhớ 120/120 mã, model nền 120/120.
- Đối chiếu log: 150/150 lần gọi VAI-1.3 và 150/150 lần gọi DeepSeek-V4-Flash trên Model Hub có dòng log tương ứng.

## Chạy bù cho đủ 10 lượt

Ghi rạng sáng 26/12/2026, sau khi nạp thêm credit và trước khi gọi câu đầu tiên của đợt này. Lúc ghi đã biết kết quả 5 lượt đầu là 7, 5, 5, 6 và 7.

- Chạy nốt lượt 6 (đã có 5 câu, đúng 3, từ tối 25/12, giữ nguyên) và chạy đủ lượt 7 tới 10. Cấu hình, prompt, cách chấm và số lần gọi song song như 5 lượt đầu.
- Báo cả 10 lượt dù kết quả thế nào, kèm riêng 5 lượt đầu và 5 lượt sau để thấy có lệch theo giờ không.
- Câu trả lời có model khác VAI-1.3 tham gia thì không phải của VAI-1.3: ghi vào `answered-by-other-model.jsonl`, báo riêng, rồi gọi lại câu đó. Tính như một lần đứt, tối đa sáu lần. Trong 150 lần của 5 lượt đầu, API luôn báo model là `VAI-Legal-1.3.3`.
- Lượt đo lại ngày 31/12 vẫn giữ.

Kết quả, ghi ngày 27/12/2026: lượt 6 tới 10 đúng 4, 5, 5, 4 và 3 câu trên 30, gộp 21/150. Cả 10 lượt là 51/300. Đợt sau có 131 lần dài từ 5.000 token trở lên, đúng 3; 19 lần ngắn hơn, đúng 18. Lần ngắn mà sai là câu 10 lượt 7, không có đáp số. 11 lần phải gọi lại vì đứt kết nối. Không có câu nào do model khác trả lời. 20 câu sai cả 10 lượt.
