# Trả lời bảo vệ: XAI đặt ở vùng nào của mô hình đề xuất (ChiliEdgeNet)

Chỉ Attention Rollout nằm bên trong mô hình. Gradient SHAP và Occlusion bao ngoài cả mô hình, nên không nói cả ba đều "tích hợp".

## Câu trả lời ngắn nên nói

> "Em dùng 3 phương pháp ở 3 vị trí khác nhau. **Attention Rollout** đọc trực tiếp ma trận attention của khối Tiny-LLM Transformer, tức là ngay trong mô hình đề xuất. Mỗi token là một ô 16×16 px trên lưới 14×14 (196 token) do CNN backbone cắt ở layer 14 tạo ra. Em nhân attention qua các lớp rồi phóng lên 224×224 để thấy vùng bệnh. **Gradient SHAP** và **Occlusion** là hai phương pháp post-hoc, chỉ tác động vào input và logit đầu ra. Hai phương pháp này dùng để đối chiếu chéo với Attention Rollout."

## Vị trí từng phương pháp (khớp với `cay-ot-2.ipynb`)

| Phương pháp | Đặt ở đâu | Loại |
|---|---|---|
| Attention Rollout | Hook vào `blk.attn` của `TinyLLMBlock`, lấy `softmax(QKᵀ)` trung bình các head (4 query head, 2 KV head) trên 196 token, sau RoPE-2D | Nội tại, dùng chính cấu trúc mô hình |
| Gradient SHAP | Toàn mô hình, từ pixel đầu vào đến logit của lớp `target` | Post-hoc, không phụ thuộc kiến trúc |
| Occlusion | Cửa sổ 32×32 trượt trên ảnh, đo độ giảm logit | Post-hoc, không phụ thuộc kiến trúc |

## Vì sao Attention Rollout chứng minh được "không phải XAI bên ngoài"

- Không cần gradient hay perturbation. Heatmap là chính trọng số attention mà mô hình dùng để phân loại.
- Hình kết quả cho thấy: leaf_spot và leaf_curl sáng đúng vùng đốm bệnh và vùng lá xoăn. Anthracnose sáng dọc thân quả.
- Cái được chứng minh là Transformer block thật sự nhìn vào vùng bệnh. CNN backbone đã gom đặc trưng cục bộ trước đó thành các token.

## Nếu bị hỏi vặn

- **Gradient SHAP và Occlusion có phải trong mô hình không?** Không. Đây là hai phương pháp model-agnostic để kiểm chứng chéo. Nếu cả ba cùng chỉ vào vùng bệnh thì kết luận đáng tin hơn, vì chúng dựa trên cơ chế khác nhau.
- **Ảnh healthy sao attention rải khắp lá?** Đúng kỳ vọng. Lá khỏe không có vùng bệnh nổi bật, nên attention không tập trung.
- **Gradient SHAP trông nhiễu.** Đúng, vì nó là attribution theo từng pixel. Vì vậy dùng nó làm đối chiếu, còn Attention Rollout và Occlusion là hai hình chính.
