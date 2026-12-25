# AIME 2025 trên VAI-1.3 qua API

Dữ liệu gốc của phép đo tối 25/12/2026: cho VAI-1.3, bán qua API trên Viettel AI Model Hub, làm 30 câu AIME 2025, lặp lại 5 lượt. DeepSeek-V4-Flash làm đối chứng 5 lượt, cùng chỗ bán, cùng script, cùng prompt, thêm 5 lượt nữa trên OpenRouter.

| Model | Số câu đúng trên 30, từng lượt | Dưới 5.000 token | Từ 5.000 token trở lên | Bảng giờ giấc |
| --- | --- | --- | --- | --- |
| VAI-1.3, Model Hub | 7, 5, 5, 6, 7 | 25/25 | 5/125 | [vai-1.3](ket-qua/vai-1.3.md) |
| DeepSeek-V4-Flash, Model Hub | 28, 29, 30, 29, 30 | 55/57 | 91/93 | [deepseek-v4-flash-model-hub](ket-qua/deepseek-v4-flash-model-hub.md) |
| DeepSeek-V4-Flash, OpenRouter | 29, 29, 30, 29, 29 | 49/49 | 97/101 | [deepseek-v4-flash-openrouter](ket-qua/deepseek-v4-flash-openrouter.md) |

Paper VAI-1.3 ([arXiv:2612.05507](https://arxiv.org/abs/2612.05507)) ghi 93,33 ở AIME-25, tức 28 trên 30 câu.

## Số này nói được gì

- Nói được: API công khai, trong khoảng 21:07 ngày 25/12 tới 00:15 ngày 26/12/2026 giờ Việt Nam, trả lời đúng 30 trên 150 lần làm.
- Không nói được: điểm trong paper sai. API tự báo tên `hosted_vllm/VAI-Legal-1.3.3`, chưa rõ có phải bản trong paper không. Phép đo cũng không tách được lỗi do model hay do cách chạy model trên máy chủ.
- Paper không ghi `temperature`, `top_p`, số token tối đa và số lượt. Ở đây dùng `temperature=1.0` và `top_p=0.95` theo khuyến nghị của NVIDIA cho Nemotron 3 Super, model nền của VAI-1.3.

## Xem ở đâu

- [`ket-qua/`](ket-qua): mỗi câu một dòng, có giờ bắt đầu, giờ xong, số token vào, số token ra, đáp số, đáp án và link tới toàn văn.
- [`tra-loi/`](tra-loi): toàn văn phần suy luận và câu trả lời, mỗi câu một file.
- [`du-lieu/`](du-lieu): JSONL đúng như script ghi lại, tách theo lượt. `goi-lai.jsonl` ghi từng lần đứt kết nối phải gọi lại. `chay-thu/` là các lần chạy thử, không tính điểm.
- [`prompt/prompt.json`](prompt/prompt.json): mẫu prompt và SHA-256 của từng prompt đã gửi.
- [`GIAO-THUC.md`](GIAO-THUC.md): cách đo và cách chấm chốt trước khi chạy, cùng những lần đổi và lý do.
- [`SHA256SUMS`](SHA256SUMS): mã băm của mọi file dữ liệu.

## Tự kiểm

```bash
python3 cham_lai.py                   # chấm lại từ dữ liệu, không cần mạng
python3 dung_lai_prompt.py prompt-day-du   # tải đề từ MathArena, ghép đúng prompt đã gửi, so SHA-256
shasum -a 256 -c SHA256SUMS
```

Chạy lại phép đo, cần khoá của Viettel AI Model Hub:

```bash
pip install httpx
MODELHUB_KEY=... python3 aime_nhieu_luot.py --ten vai-moi --luot 5 --raw ./ket-qua-moi
```

## Về giờ giấc

Giờ do máy đo ghi lúc nhận xong câu trả lời, nên tự nó không phải bằng chứng độc lập. Bên bán API đối chiếu được với log của họ: mỗi dòng có giờ tới từng giây, số token vào và số token ra. Các lượt của VAI-1.3, lượt 1 của DeepSeek trên Model Hub và 80 câu đầu trên OpenRouter không có mã request, vì script lúc đó chưa ghi lại. Từ sau đó thì có, ở trường `id`.

24 trên 30 lần gọi lại của VAI-1.3 là do mạng của máy đo rớt lúc 23:05 tới 23:07.

## Giấy phép

Đề AIME 2025 lấy từ [MathArena/aime_2025](https://huggingface.co/datasets/MathArena/aime_2025), giấy phép CC BY-NC-SA 4.0, đề gốc của Mathematical Association of America. Repo không chép lại bộ đề, nhưng câu trả lời của model có nhắc lại đề, nên dữ liệu ở `du-lieu/`, `tra-loi/`, `ket-qua/` và `prompt/` dùng [CC BY-NC-SA 4.0](LICENSE-DU-LIEU.txt). Mã nguồn dùng [MIT](LICENSE).

Thấy chỗ nào sai thì mở issue.

## In English

Raw data of a run on 25 December 2026: VAI-1.3, served through the Viettel AI Model Hub API, answered the 30 AIME 2025 problems in five runs and got 7, 5, 5, 6 and 7 right. DeepSeek-V4-Flash on the same hub, with the same script and prompt, is the control: 28, 29, 30, 29 and 30 right. The API reports its model as `hosted_vllm/VAI-Legal-1.3.3`; whether that is the checkpoint in the paper is unknown, so these numbers do not show that the paper's 93.33 is wrong. Every response is in `tra-loi/` with start and end times (UTC+7).
