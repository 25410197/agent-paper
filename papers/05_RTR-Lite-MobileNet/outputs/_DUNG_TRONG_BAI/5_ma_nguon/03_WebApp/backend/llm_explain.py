# -*- coding: utf-8 -*-
"""Gọi Gemini API để diễn giải kết quả chẩn đoán bằng ngôn ngữ tự nhiên."""
import os

from google import genai

GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY', '')
GEMINI_MODEL = os.environ.get('GEMINI_MODEL', 'gemini-3.1-flash-lite')

_client = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None

PROMPT_TEMPLATE = """Bạn là trợ lý nông nghiệp, giải thích kết quả một model AI chẩn đoán bệnh lá cây cho người nông dân không rành kỹ thuật.

Dữ liệu từ model:
- Dự đoán: {top} (độ tin cậy {confidence:.2f}%)
- Xếp hạng toàn bộ các lớp: {ranking_str}
- Các phương pháp giải thích (XAI) và vùng ảnh chúng làm nổi bật:
{xai_str}

Hãy viết một đoạn giải thích ngắn gọn (150-250 chữ), bằng tiếng Việt, gồm:
1. Mô tả ngắn gọn bệnh "{top}" là gì, triệu chứng thường gặp.
2. Nhận định độ tin cậy của model: dựa vào khoảng cách xác suất giữa lớp dự đoán và lớp xếp thứ 2, model chắc chắn hay còn phân vân.
3. Diễn giải vì sao model tập trung vào các vùng ảnh đã nêu (các phương pháp XAI có đồng thuận không) để đưa ra kết luận này.
4. Khuyến nghị xử lý ngắn gọn.
Kết thúc bằng một câu lưu ý: đây là công cụ hỗ trợ tham khảo, không thay thế chẩn đoán của chuyên gia nông nghiệp.
Không dùng markdown, không dùng tiêu đề, viết thành đoạn văn liền mạch hoặc gạch đầu dòng đơn giản bằng dấu '-'.
"""


async def explain(top, confidence, ranking, xai_regions=None):
    """Trả về đoạn văn giải thích (str) hoặc None nếu thiếu key / lỗi API.

    xai_regions: dict {tên_phương_pháp: {'region':..., 'concentration':...}} (khớp NB2).
    """
    if _client is None:
        return None

    ranking_str = ', '.join(f"{r['label']} {r['prob']*100:.2f}%" for r in ranking)
    xai_regions = xai_regions or {}
    if xai_regions:
        xai_str = '\n'.join(
            f"  - {name}: {d.get('region', 'không rõ')} (tập trung {d.get('concentration', 'không rõ')})"
            for name, d in xai_regions.items()
        )
    else:
        xai_str = '  - (không có dữ liệu XAI)'
    prompt = PROMPT_TEMPLATE.format(
        top=top,
        confidence=confidence * 100,
        ranking_str=ranking_str,
        xai_str=xai_str,
    )

    try:
        resp = await _client.aio.models.generate_content(model=GEMINI_MODEL, contents=prompt)
        return (resp.text or '').strip() or None
    except Exception as e:
        print('[LLM] Gemini explain lỗi:', e)
        return None


CHAT_SYSTEM = """Bạn là trợ lý nông nghiệp thân thiện, trả lời câu hỏi của người nông dân về bệnh lá cây.
Bối cảnh: một model AI vừa chẩn đoán ảnh lá cây với kết quả bên dưới. Hãy trả lời NGẮN GỌN (dưới 180 chữ),
bằng tiếng Việt, thực tế và dễ hiểu. Nếu câu hỏi ngoài phạm vi bệnh cây, lịch sự hướng về chủ đề.
Không dùng markdown/tiêu đề. Cuối cùng nếu là lời khuyên xử lý, thêm câu lưu ý đây chỉ là tham khảo.

Kết quả chẩn đoán hiện tại:
- Dự đoán: {top} (độ tin cậy {confidence:.2f}%)
- Xếp hạng: {ranking_str}
- Vùng ảnh các phương pháp XAI làm nổi bật:
{xai_str}
"""


async def chat(question, context=None, history=None):
    """Hỏi-đáp follow-up có ngữ cảnh chẩn đoán. Trả (str) hoặc None."""
    if _client is None:
        return None

    context = context or {}
    history = history or []
    ranking = context.get('ranking', []) or []
    ranking_str = ', '.join(f"{r['label']} {r['prob']*100:.2f}%" for r in ranking) or 'không rõ'
    xai_regions = context.get('xai_regions', {}) or {}
    if xai_regions:
        xai_str = '\n'.join(
            f"  - {name}: {d.get('region', 'không rõ')} (tập trung {d.get('concentration', 'không rõ')})"
            for name, d in xai_regions.items()
        )
    else:
        xai_str = '  - (không có)'

    system = CHAT_SYSTEM.format(
        top=context.get('top', 'không rõ'),
        confidence=float(context.get('confidence', 0.0)) * 100,
        ranking_str=ranking_str,
        xai_str=xai_str,
    )
    # Gộp system + lịch sử hội thoại + câu hỏi mới thành 1 prompt văn bản.
    lines = [system, '']
    for turn in history[-6:]:
        role = 'Người dùng' if turn.get('role') == 'user' else 'Trợ lý'
        lines.append(f"{role}: {turn.get('content', '')}")
    lines.append(f"Người dùng: {question}")
    lines.append("Trợ lý:")
    prompt = '\n'.join(lines)

    try:
        resp = await _client.aio.models.generate_content(model=GEMINI_MODEL, contents=prompt)
        return (resp.text or '').strip() or None
    except Exception as e:
        print('[LLM] Gemini chat lỗi:', e)
        return None
