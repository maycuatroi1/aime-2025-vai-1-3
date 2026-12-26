# AIME 2025 trên VAI-1.3 qua API

Dữ liệu gốc của phép đo ngày 25 và 26/12/2026: cho VAI-1.3, bán qua API trên Viettel AI Model Hub, làm 30 câu AIME 2025, lặp lại 10 lượt. Ba model khác làm cùng đề, cùng prompt, cùng script để đối chứng, mỗi nơi 5 lượt. Nemotron 3 Super là model nền của VAI-1.3.

Bài viết: [Soi bảng điểm VAI-1.3 của Viettel AI](https://www.omelet.tech/vai-1-3-viettel-ai/).

| Model | Số câu đúng trên 30, từng lượt | Gộp | Dưới 5.000 token | Từ 5.000 token trở lên | Điểm AIME-25 trong paper VAI-1.3 | Bảng giờ giấc |
| --- | --- | --- | --- | --- | --- | --- |
| VAI-1.3, Model Hub | 7, 5, 5, 6, 7, 4, 5, 5, 4, 3 | 51/300 | 43/44 | 8/256 | 93,33 | [vai-1.3](results/vai-1.3.md) |
| Nemotron 3 Super, OpenRouter | 27, 27, 24, 26, 23 | 127/150 | 48/48 | 79/102 | 80,00 | [nemotron-3-super-openrouter](results/nemotron-3-super-openrouter.md) |
| gpt-oss-120b mức `medium`, OpenRouter | 27, 23, 26, 20, 25 | 121/150 | 74/82 | 47/68 | 76,67 | [gpt-oss-120b-openrouter](results/gpt-oss-120b-openrouter.md) |
| DeepSeek-V4-Flash, Model Hub | 28, 29, 30, 29, 30 | 146/150 | 55/57 | 91/93 | không có | [deepseek-v4-flash-model-hub](results/deepseek-v4-flash-model-hub.md) |
| DeepSeek-V4-Flash, OpenRouter | 29, 29, 30, 29, 29 | 146/150 | 49/49 | 97/101 | không có | [deepseek-v4-flash-openrouter](results/deepseek-v4-flash-openrouter.md) |

VAI-1.3 chạy hai đợt: lượt 1 tới 5 từ 21:07 ngày 25/12 tới 00:15 ngày 26/12, đúng 30/150; phần còn lại xong lúc 06:03 ngày 26/12, lượt 6 tới 10 đúng 21/150. Hai đợt cùng cấu hình.

Điểm ở cột paper lấy từ Table 5 của [arXiv:2612.05507](https://arxiv.org/abs/2612.05507). [Trang bán VAI 1.3](https://platform.viettelai.vn/vi/models/VAI-Legal-1.3.3) in lại điểm 93,33.

## Đã loại những chỗ nào người đo có thể sai

| Nghi vấn | Cách thử | Kết quả |
| --- | --- | --- |
| Sai đề, prompt hoặc script | Cho ba model khác làm cùng đề, cùng script | Đúng 146, 127 và 121 trên 150 |
| Gọi API sai cấu hình | Dùng system prompt và `temperature=0.7` như mã mẫu của Viettel trên các câu từng sai cả 5 lượt | Đúng 1 trên 7 |
| Bộ lấy đáp số quá chặt | Nhặt cả đáp số trong phần suy luận khi câu trả lời không có | Thêm đúng 1 câu trên 300 |
| Máy đo ghi sai số token hay giờ | Ghép với trang Logs trong tài khoản Model Hub | Khớp cả 150 lần gọi của 5 lượt VAI-1.3 đầu và 150 lần gọi DeepSeek. Lượt 6 tới 10 chưa ghép |
| Model không đọc được input dài | Hỏi lại tám mã số sau khi đọc tới gần 20.000 token | Nhớ 120 trên 120 mã |

## Số này nói được gì

- Nói được: API công khai, trong khoảng 21:07 ngày 25/12 tới 06:03 ngày 26/12/2026 giờ Việt Nam, trả lời đúng 51 trên 300 lần làm. Cả hai đợt nằm trong một đêm.
- Không nói được: điểm trong paper sai. API tự báo tên `hosted_vllm/VAI-Legal-1.3.3`, chưa rõ có phải bản trong paper không. Phép đo cũng không tách được lỗi do model hay do cách chạy model trên máy chủ.
- Nemotron 3 Super sai 23 lần, trong đó 21 lần bị nhà cung cấp cắt ở 65.536 token khi chưa nghĩ xong, dù script xin tới 128.000. Điểm của nó vì vậy có thể còn thấp hơn khả năng thật.
- Giao thức ban đầu định 10 lượt, giảm còn 5 vì credit khi lượt 1 mới có 17 câu. Có thêm credit thì chạy bù cho đủ 10, cách làm ghi trong `PROTOCOL.md` trước khi chạy. Lượt 6 gồm 5 câu làm từ đợt đầu, đúng 3, và 25 câu làm ở đợt sau.
- Số token vào của VAI-1.3 luôn nhiều hơn model nền 128 token cho cùng một đề, nên có thể máy chủ tự chèn thêm một đoạn trước prompt.
- Giờ bắt đầu do máy đo ghi lệch log của Viettel không quá 4 giây ở 149 lần và 31 giây ở một lần, tính trên 5 lượt đầu.
- 14 trên 150 lần gọi VAI-1.3 bị trừ nhiều credit hơn số token API báo về, có thể do máy chủ chạy lại giữa chừng. Bỏ hết 14 lần đó thì còn đúng 27 trên 136. Số này cũng tính trên 5 lượt đầu.
- Paper không ghi `temperature`, `top_p`, số token tối đa và số lượt, nên cột paper và các cột đo không chắc cùng điều kiện.

## Gọi VAI-1.3 mà Qwen3-32B trả lời

Hai lần gọi `VAI-1.3` được ghi trong log của Viettel là `Qwen3 32B`:

| Bắt đầu | Request ID | Token vào | Token ra | Ghi chú |
| --- | --- | ---: | ---: | --- |
| 25/12/2026 22:52:25 | `chatcmpl-a553028b-d1ce-4c88-987c-002116a8de26` | 407 | 9.028 | Script chỉ gọi `VAI-1.3`, và lần gọi này bắt đầu 1 giây sau khi câu 22 lượt 3 xong. Máy đo mất kết nối lúc 23:05 nên không nhận được câu trả lời |
| 26/12/2026 02:04:16 | `chatcmpl-5d27eca6-726d-47b4-901e-12abc5962a2b` | 39.567 | 1.393 | [Toàn văn](responses/vai-1.3-vendor-settings/run-1/problem-09.txt), API trả về `model` là `custom_openai/Qwen/Qwen3-32B-FP8` |

Viettel không công bố Model Hub chạy bằng phần mềm gì. Cả 13 header `x-aihub-` trong [một câu trả lời](console-log/response-headers.txt) đều có header `x-litellm-` cùng tên trong mã nguồn LiteLLM, và tiền tố `hosted_vllm/`, `custom_openai/` trong trường `model` cũng là tên nhà cung cấp của LiteLLM. Cơ chế gần như chắc là tính năng dự phòng khi stream đứt của nó: [mã nguồn](https://github.com/BerriAI/litellm/blob/v1.81.0-stable/litellm/router.py#L1405-L1445) ghép đề, một câu nhắc hệ thống và phần đã viết rồi gửi cho model khác. `reproduce_fallback_tokens.py` dựng lại yêu cầu đó và đếm bằng tokenizer của Qwen3-32B, ra 39.567 và 407, trùng cả hai dòng log. Ở lần 02:04, Qwen3-32B giải lại từ đầu, viết được 1.393 token thì chạm [giới hạn ngữ cảnh 40.960](https://huggingface.co/Qwen/Qwen3-32B-FP8/blob/main/config.json) của nó.

Ảnh chụp: [hai dòng log](console-log/viettel-console-log-qwen-rows.png), [chi tiết lần 02:04](console-log/viettel-console-log-qwen-detail.png).

Cả hai lần đều nằm ngoài 300 lần tính điểm. Trong 300 lần đó, API luôn báo model là `hosted_vllm/VAI-Legal-1.3.3`. Trang chủ Model Hub ghi dữ liệu được xử lý hoàn toàn tại trung tâm dữ liệu của Viettel, và Qwen3-32B cũng nằm trong bảng giá ở đó. Không có dấu hiệu dữ liệu đi ra ngoài Viettel.

## Xem ở đâu

- [`results/`](results): mỗi câu một dòng, có giờ bắt đầu, giờ xong, số token vào, số token ra, đáp số, đáp án và link tới toàn văn.
- [`responses/`](responses): toàn văn phần suy luận và câu trả lời, mỗi câu một file.
- [`console-log/`](console-log): `all-calls.csv` là toàn bộ 404 dòng log trong tài khoản, cột `recorded_as` cho biết dòng đó ứng với câu trả lời nào. Hai file còn lại ghép từng lần tính điểm với log, có request ID, số credit và số giây. Kèm [ảnh chụp trang Logs](console-log/viettel-console-log-run-1-problem-1.png).
- [`data/`](data): JSONL do script ghi lại, tách theo lượt. `retries.jsonl` ghi từng lần đứt kết nối phải gọi lại. `trials/` là các lần chạy thử, không tính điểm. `recall/` là phép thử trí nhớ.
- [`prompts/prompts.json`](prompts/prompts.json): mẫu prompt và SHA-256 của từng prompt đã gửi.
- [`PROTOCOL.md`](PROTOCOL.md): cách đo và cách chấm chốt trước khi chạy, cùng những lần đổi và lý do.
- [`SHA256SUMS`](SHA256SUMS): mã băm của mọi file dữ liệu.

## Tự kiểm

```bash
python3 regrade.py                    # chấm lại từ dữ liệu, không cần mạng
python3 rebuild_prompts.py full-prompts   # tải đề từ MathArena, ghép đúng prompt đã gửi, so SHA-256
shasum -a 256 -c SHA256SUMS
pip install tokenizers jinja2 && python3 reproduce_fallback_tokens.py   # dựng lại số token của hai lần Qwen trả lời thay
```

Chạy lại phép đo, cần khoá của Viettel AI Model Hub:

```bash
pip install httpx
MODELHUB_KEY=... python3 run_aime.py --series vai-1.3-rerun --runs 5
```

## Về giờ giấc

Giờ trong `results/` và `responses/` do máy đo ghi. Giờ trong `console-log/` do máy chủ của Viettel ghi, nên Viettel AI tra được từng lần gọi theo request ID.

24 trên 30 lần gọi lại của VAI-1.3 là do mạng của máy đo rớt lúc 23:05 tới 23:07.

## Giấy phép

Đề AIME 2025 lấy từ [MathArena/aime_2025](https://huggingface.co/datasets/MathArena/aime_2025), giấy phép CC BY-NC-SA 4.0, đề gốc của Mathematical Association of America. Repo không chép lại bộ đề, nhưng câu trả lời của model có nhắc lại đề, nên dữ liệu ở `data/`, `responses/`, `results/`, `console-log/` và `prompts/` dùng [CC BY-NC-SA 4.0](LICENSE-DATA.txt). Mã nguồn dùng [MIT](LICENSE).

Thấy chỗ nào sai thì mở issue.

## In English

Raw data of a test on 25 and 26 December 2026: VAI-1.3, served through the Viettel AI Model Hub API, answered the 30 AIME 2025 problems in five runs and got 7, 5, 5, 6 and 7 right (20%). Its paper and its product page report 93.33. With the same script and prompts, Nemotron 3 Super (its base model) got 127 of 150 right and gpt-oss-120b got 121 of 150 on OpenRouter, and DeepSeek-V4-Flash got 146 of 150 on the same Viettel hub. All 300 scored calls to the hub match rows in the vendor's own console log. The API reports its model as `hosted_vllm/VAI-Legal-1.3.3`; whether that is the checkpoint in the paper is unknown, so these numbers do not show that the paper's score is wrong. Two VAI-1.3 calls outside the scored runs were finished by Qwen3-32B; `reproduce_fallback_tokens.py` shows that both token counts in the vendor's log match LiteLLM's mid-stream fallback exactly.
