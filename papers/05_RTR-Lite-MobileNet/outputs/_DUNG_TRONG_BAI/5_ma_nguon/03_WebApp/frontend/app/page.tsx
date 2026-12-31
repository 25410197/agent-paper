'use client';

import { useEffect, useRef, useState } from 'react';
import {
  Bar,
  BarChart,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? 'http://localhost:8000';

type FocusRegion = { region: string; concentration: string };

type PredictResponse = {
  top: string;
  confidence: number;
  margin: number;
  uncertain: boolean;
  ood: boolean;
  probs: Record<string, number>;
  ranking: { label: string; prob: number }[];
  input_shown?: string;
  infer_ms?: number;
  rollout?: string;
  shap?: string;
  occ?: string;
  consensus?: string;
  xai_rollout?: FocusRegion;
  xai_shap?: FocusRegion;
  xai_occ?: FocusRegion;
  xai_consensus?: FocusRegion;
  agreement?: number;
  explanation?: string | null;
};

type ModelInfo = {
  name: string;
  arch: string;
  params: number;
  size_mb: number;
  classes: string[];
  num_classes: number;
  img_size: number;
  test_accuracy: number;
  device: string;
  latency_ms: number;
  gemini: boolean;
};

type ChatMsg = { role: 'user' | 'assistant'; content: string };

const XAI_META = [
  { key: 'rollout', label: 'Attention Rollout', desc: 'Vùng mà Transformer chú ý (nhân attention qua các lớp).' },
  { key: 'shap', label: 'Gradient SHAP', desc: 'Mức đóng góp của từng pixel vào dự đoán.' },
  { key: 'occ', label: 'Occlusion', desc: 'Che vùng nào thì kết quả thay đổi nhiều nhất.' },
  { key: 'consensus', label: 'Đồng thuận (3 PP)', desc: 'Trung bình 3 phương pháp — vùng cả ba cùng đồng ý.' },
] as const;

const SAMPLES = [
  { label: 'anthracnose', src: '/samples/anthracnose.jpg' },
  { label: 'healthy', src: '/samples/healthy.jpg' },
  { label: 'leaf_curl', src: '/samples/leaf_curl.jpg' },
  { label: 'leaf_spot', src: '/samples/leaf_spot.jpg' },
  { label: 'yellow_leaf', src: '/samples/yellow_leaf.jpg' },
];

const DEFAULT_CORR = { blur: 0, dark: 1 };

function fmtParams(n: number) {
  return n >= 1e6 ? `${(n / 1e6).toFixed(2)}M` : `${(n / 1e3).toFixed(0)}K`;
}

export default function Page() {
  const [info, setInfo] = useState<ModelInfo | null>(null);
  const [preview, setPreview] = useState<string | null>(null);
  const [result, setResult] = useState<PredictResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [dragActive, setDragActive] = useState(false);
  const [opacity, setOpacity] = useState(0.6);

  const fileRef = useRef<File | null>(null);
  const [corr, setCorr] = useState(DEFAULT_CORR);
  const [robust, setRobust] = useState<PredictResponse | null>(null);
  const [robustBusy, setRobustBusy] = useState(false);

  const [chat, setChat] = useState<ChatMsg[]>([]);
  const [chatInput, setChatInput] = useState('');
  const [chatBusy, setChatBusy] = useState(false);

  useEffect(() => {
    fetch(`${API_URL}/info`).then((r) => r.json()).then(setInfo).catch(() => setInfo(null));
  }, []);

  async function callPredict(file: File, opts: Record<string, string>) {
    const q = new URLSearchParams(opts).toString();
    const fd = new FormData();
    fd.append('file', file);
    const res = await fetch(`${API_URL}/predict?${q}`, { method: 'POST', body: fd });
    if (!res.ok) {
      const body = await res.json().catch(() => null);
      throw new Error(typeof body?.detail === 'string' ? body.detail : `HTTP ${res.status}`);
    }
    return (await res.json()) as PredictResponse;
  }

  async function runPredict(file: File) {
    fileRef.current = file;
    setPreview(URL.createObjectURL(file));
    setResult(null);
    setRobust(null);
    setChat([]);
    setCorr(DEFAULT_CORR);
    setError(null);
    setLoading(true);
    try {
      setResult(
        await callPredict(file, {
          rollout: 'true', shap: 'true', occ: 'true', explain: 'true',
        }),
      );
    } catch (err: any) {
      setError(String(err?.message ?? err));
    } finally {
      setLoading(false);
    }
  }

  function onFileInput(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (file) runPredict(file);
  }

  function onDrop(e: React.DragEvent<HTMLDivElement>) {
    e.preventDefault();
    setDragActive(false);
    const file = e.dataTransfer.files?.[0];
    if (file) runPredict(file);
  }

  async function runSample(src: string, label: string) {
    try {
      const blob = await (await fetch(src)).blob();
      runPredict(new File([blob], `${label}.jpg`, { type: blob.type || 'image/jpeg' }));
    } catch {
      setError('Không tải được ảnh mẫu. Hãy đặt ảnh vào frontend/public/samples/.');
    }
  }

  // Robustness: kéo thanh nhiễu -> dự đoán nhanh (tắt XAI) trên ảnh đã nhiễu.
  useEffect(() => {
    const active = corr.blur !== 0 || corr.dark !== 1;
    if (!fileRef.current || !active) {
      setRobust(null);
      return;
    }
    const t = setTimeout(async () => {
      setRobustBusy(true);
      try {
        setRobust(
          await callPredict(fileRef.current!, {
            rollout: 'false', shap: 'false', occ: 'false', explain: 'false',
            blur: String(corr.blur), dark: String(corr.dark),
          }),
        );
      } catch {
        /* ignore */
      } finally {
        setRobustBusy(false);
      }
    }, 350);
    return () => clearTimeout(t);
  }, [corr]);

  async function sendChat() {
    const q = chatInput.trim();
    if (!q || !result) return;
    setChatInput('');
    const history = [...chat, { role: 'user' as const, content: q }];
    setChat(history);
    setChatBusy(true);
    try {
      const res = await fetch(`${API_URL}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          question: q,
          context: {
            top: result.top,
            confidence: result.confidence,
            ranking: result.ranking,
            xai_regions: {
              'Attention Rollout': result.xai_rollout,
              'Gradient SHAP': result.xai_shap,
              'Occlusion': result.xai_occ,
            },
          },
          history: chat,
        }),
      });
      const data = await res.json();
      setChat([...history, { role: 'assistant', content: data.answer ?? '(LLM không khả dụng — kiểm tra GEMINI_API_KEY)' }]);
    } catch (err: any) {
      setChat([...history, { role: 'assistant', content: `Lỗi: ${String(err?.message ?? err)}` }]);
    } finally {
      setChatBusy(false);
    }
  }

  const chartData = result?.ranking.map((r) => ({
    label: r.label,
    pct: Math.round(r.prob * 10000) / 100,
    isTop: r.label === result.top,
  }));

  const xaiViews = result
    ? XAI_META.map((m) => ({
        ...m,
        img: (result as any)[m.key] as string | undefined,
        focus: (result as any)[`xai_${m.key}`] as FocusRegion | undefined,
      })).filter((v) => v.img)
    : [];

  const conf = result?.confidence ?? 0;
  const confColor = conf >= 0.85 ? '#15803d' : conf >= 0.6 ? '#d97706' : '#dc2626';

  return (
    <main className="mx-auto max-w-5xl px-6 py-10">
      <header className="mb-6">
        <h1 className="text-3xl font-bold text-emerald-800">🌿 Chẩn đoán bệnh lá ớt — ChiliEdgeNet</h1>
        <p className="mt-1 text-slate-600">
          CNN nhẹ + Tiny-LLM Transformer, kèm giải thích trực quan (Attention Rollout · Gradient
          SHAP · Occlusion) và diễn giải bằng AI.
        </p>
      </header>

      {/* Model card */}
      {info && (
        <div className="mb-6 grid grid-cols-2 gap-3 sm:grid-cols-4">
          {[
            { k: 'Tham số', v: fmtParams(info.params) },
            { k: 'Accuracy (test)', v: `${(info.test_accuracy * 100).toFixed(2)}%` },
            { k: 'Số lớp', v: String(info.num_classes) },
            { k: 'Thiết bị', v: info.device.toUpperCase() },
          ].map((s) => (
            <div key={s.k} className="rounded-xl border border-slate-200 bg-white px-3 py-2 text-center shadow-sm">
              <div className="text-lg font-bold text-emerald-700">{s.v}</div>
              <div className="text-xs text-slate-500">{s.k}</div>
            </div>
          ))}
        </div>
      )}

      {info && !info.gemini && (
        <div className="mb-6 rounded-xl border border-amber-300 bg-amber-50 px-4 py-3 text-sm text-amber-800">
          ⚠️ Backend chưa cấu hình <code>GEMINI_API_KEY</code> — phần diễn giải &amp; chat AI sẽ không khả dụng.
        </div>
      )}

      {/* Upload */}
      <div
        onDragOver={(e) => { e.preventDefault(); setDragActive(true); }}
        onDragLeave={() => setDragActive(false)}
        onDrop={onDrop}
        className={`flex flex-col items-center justify-center rounded-2xl border-2 border-dashed p-8 text-center transition-colors ${
          dragActive ? 'border-emerald-500 bg-emerald-50' : 'border-slate-300 bg-white'
        }`}
      >
        <p className="mb-3 text-slate-600">Kéo-thả ảnh lá hoặc quả ớt vào đây, hoặc</p>
        <label className="cursor-pointer rounded-lg bg-emerald-600 px-4 py-2 font-medium text-white shadow hover:bg-emerald-700">
          Chọn ảnh
          <input type="file" accept="image/*" onChange={onFileInput} className="hidden" />
        </label>
        <p className="mt-3 text-xs text-slate-500">
          Chỉ dùng cho ảnh lá hoặc quả ớt.
        </p>
      </div>

      {/* Sample gallery */}
      <div className="mt-4">
        <p className="mb-2 text-sm text-slate-500">Hoặc thử nhanh với ảnh mẫu:</p>
        <div className="flex flex-wrap gap-3">
          {SAMPLES.map((s) => (
            <button
              key={s.label}
              onClick={() => runSample(s.src, s.label)}
              className="group flex flex-col items-center"
              title={s.label}
            >
              <img
                src={s.src}
                alt={s.label}
                className="h-16 w-16 rounded-lg border border-slate-200 object-cover transition group-hover:ring-2 group-hover:ring-emerald-500"
                onError={(e) => { (e.currentTarget.parentElement as HTMLElement).style.display = 'none'; }}
              />
              <span className="mt-1 text-[11px] text-slate-500">{s.label}</span>
            </button>
          ))}
        </div>
      </div>

      {loading && (
        <div className="mt-8 animate-pulse rounded-2xl bg-white p-6 shadow">
          <div className="h-4 w-1/3 rounded bg-slate-200" />
          <div className="mt-4 h-40 rounded bg-slate-200" />
        </div>
      )}

      {error && (
        <div className="mt-6 rounded-xl border border-red-300 bg-red-50 px-4 py-3 text-sm text-red-700">
          Lỗi: {error}
        </div>
      )}

      {result && (
        <section className="mt-8 space-y-6">
          {/* Kết quả + gauge */}
          <div className="rounded-2xl bg-white p-6 shadow">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <h2 className="text-xl font-semibold">
                Kết quả: <span className="text-emerald-700">{result.top}</span>
              </h2>
              <div className="text-right">
                <div className="text-2xl font-bold" style={{ color: confColor }}>
                  {(conf * 100).toFixed(2)}%
                </div>
                <div className="text-xs text-slate-500">độ tin cậy</div>
              </div>
            </div>
            <div className="mt-2 h-3 w-full overflow-hidden rounded-full bg-slate-100">
              <div className="h-full rounded-full transition-all" style={{ width: `${conf * 100}%`, background: confColor }} />
            </div>
            {typeof result.infer_ms === 'number' && (
              <p className="mt-2 text-xs text-slate-400">Thời gian suy luận: {result.infer_ms.toFixed(1)} ms</p>
            )}
            {result.ood ? (
              <p className="mt-3 rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">
                🚫 Ảnh khác nhiều so với ảnh mô hình đã học: có thể <b>không phải lá hoặc quả ớt</b>, hoặc ảnh quá mờ, quá tối. Không nên dùng kết quả này.
              </p>
            ) : result.uncertain ? (
              <p className="mt-3 rounded-lg bg-amber-50 px-3 py-2 text-sm text-amber-700">
                ⚠️ Model còn <b>phân vân</b> (khoảng cách với lớp thứ 2 nhỏ: {(result.margin * 100).toFixed(1)}%).
              </p>
            ) : null}
          </div>

          {/* XAI + opacity slider */}
          <div className="rounded-2xl bg-white p-6 shadow">
            <div className="mb-3 flex flex-wrap items-center justify-between gap-3">
              <h3 className="text-lg font-semibold">Giải thích trực quan (XAI)</h3>
              <div className="flex items-center gap-2 text-sm text-slate-500">
                <label className="flex items-center gap-2">
                  Độ đậm
                  <input type="range" min={0} max={1} step={0.05} value={opacity}
                    onChange={(e) => setOpacity(Number(e.target.value))} />
                </label>
              </div>
            </div>
            <div className="flex flex-wrap gap-4">
              {preview && (
                <figure className="m-0">
                  <img src={result.input_shown ?? preview} alt="input" className="h-[190px] w-[190px] rounded-xl border border-slate-200 object-cover" />
                  <figcaption className="mt-1 text-center text-xs text-slate-500">Ảnh gốc</figcaption>
                </figure>
              )}
              {xaiViews.map((v) => (
                <figure key={v.key} className="m-0" title={v.desc}>
                  <div className="relative h-[190px] w-[190px]">
                    <img src={result.input_shown ?? preview ?? v.img} alt="" className="absolute inset-0 h-full w-full rounded-xl border border-slate-200 object-cover" />
                    <img src={v.img} alt={v.key} style={{ opacity }} className="absolute inset-0 h-full w-full rounded-xl border border-slate-200 object-cover" />
                  </div>
                  <figcaption className="mt-1 w-[190px] text-center text-xs text-slate-500">
                    <span className="font-medium text-slate-700">{v.label}</span>
                    {v.focus && (<><br />{v.focus.region} · tập trung {v.focus.concentration}</>)}
                  </figcaption>
                </figure>
              ))}
            </div>
            <p className="mt-3 text-xs text-slate-400">
              Di chuột vào mỗi ảnh để xem phương pháp hoạt động thế nào. “Đồng thuận” = trung bình 3 phương pháp; càng cao càng đáng tin.
            </p>
          </div>

          {/* Ranking */}
          <div className="rounded-2xl bg-white p-6 shadow">
            <h3 className="mb-3 text-lg font-semibold">Xếp hạng các lớp</h3>
            <ResponsiveContainer width="100%" height={40 * (chartData?.length ?? 1) + 20}>
              <BarChart data={chartData} layout="vertical" margin={{ left: 20 }}>
                <XAxis type="number" domain={[0, 100]} tickFormatter={(v) => `${v}%`} />
                <YAxis type="category" dataKey="label" width={100} />
                <Tooltip formatter={(v) => `${Number(v).toFixed(2)}%`} />
                <Bar dataKey="pct" radius={[0, 6, 6, 0]}>
                  {chartData?.map((entry) => (
                    <Cell key={entry.label} fill={entry.isTop ? '#15803d' : '#7dd3fc'} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>

          {/* Robustness demo */}
          <div className="rounded-2xl bg-white p-6 shadow">
            <h3 className="mb-1 text-lg font-semibold">🛡️ Kiểm tra độ bền (Robustness)</h3>
            <p className="mb-4 text-sm text-slate-500">
              Kéo thanh để làm ảnh mờ / tối — xem model có giữ đúng chẩn đoán không.
            </p>
            <div className="flex flex-wrap gap-6">
              <div className="flex-1 space-y-3 min-w-[240px]">
                {[
                  { k: 'blur', label: 'Mờ (blur)', min: 0, max: 5, step: 0.5, val: corr.blur, base: 0 },
                  { k: 'dark', label: 'Tối (brightness)', min: 0.2, max: 1, step: 0.05, val: corr.dark, base: 1 },
                ].map((s) => (
                  <label key={s.k} className="block text-sm">
                    <span className="text-slate-600">{s.label}: <b>{s.val}</b></span>
                    <input type="range" min={s.min} max={s.max} step={s.step} value={s.val}
                      className="w-full"
                      onChange={(e) => setCorr((c) => ({ ...c, [s.k]: Number(e.target.value) } as typeof DEFAULT_CORR))} />
                  </label>
                ))}
                <button onClick={() => setCorr(DEFAULT_CORR)} className="rounded-lg border border-slate-300 px-3 py-1 text-sm text-slate-600 hover:bg-slate-50">
                  Đặt lại
                </button>
              </div>
              <div className="flex items-center gap-4">
                <figure className="m-0">
                  <img src={robust?.input_shown ?? result.input_shown ?? preview ?? ''} alt="corrupted" className="h-[160px] w-[160px] rounded-xl border border-slate-200 object-cover" />
                  <figcaption className="mt-1 text-center text-xs text-slate-500">Ảnh sau nhiễu</figcaption>
                </figure>
                <div className="text-sm">
                  {robustBusy ? (
                    <span className="text-slate-400">Đang chấm…</span>
                  ) : robust ? (
                    <>
                      <div className="text-slate-500">Dự đoán trên ảnh nhiễu:</div>
                      <div className="text-lg font-bold" style={{ color: robust.top === result.top ? '#15803d' : '#dc2626' }}>
                        {robust.top} ({(robust.confidence * 100).toFixed(1)}%)
                      </div>
                      <div className={robust.top === result.top ? 'text-emerald-600' : 'text-red-600'}>
                        {robust.top === result.top ? '✓ Giữ đúng chẩn đoán' : '✗ Đã đổi so với ảnh gốc'}
                      </div>
                    </>
                  ) : (
                    <span className="text-slate-400">Kéo thanh để bắt đầu.</span>
                  )}
                </div>
              </div>
            </div>
          </div>

          {/* LLM explanation */}
          {result.explanation && (
            <div className="rounded-2xl bg-white p-6 shadow">
              <h3 className="mb-3 text-lg font-semibold">🤖 Giải thích từ AI</h3>
              <p className="whitespace-pre-line text-sm leading-relaxed text-slate-700">{result.explanation}</p>
            </div>
          )}

          {/* Chat */}
          {info?.gemini && (
            <div className="rounded-2xl bg-white p-6 shadow">
              <h3 className="mb-3 text-lg font-semibold">💬 Hỏi thêm về bệnh này</h3>
              <div className="mb-3 space-y-2">
                {chat.length === 0 && (
                  <div className="flex flex-wrap gap-2">
                    {['Cách phòng trị bệnh này?', 'Nguyên nhân do đâu?', 'Có lây sang cây khác không?'].map((q) => (
                      <button key={q} onClick={() => { setChatInput(q); }}
                        className="rounded-full border border-emerald-200 bg-emerald-50 px-3 py-1 text-xs text-emerald-700 hover:bg-emerald-100">
                        {q}
                      </button>
                    ))}
                  </div>
                )}
                {chat.map((m, i) => (
                  <div key={i} className={`max-w-[85%] rounded-xl px-3 py-2 text-sm ${
                    m.role === 'user' ? 'ml-auto bg-emerald-600 text-white' : 'bg-slate-100 text-slate-700'
                  }`}>
                    <p className="whitespace-pre-line">{m.content}</p>
                  </div>
                ))}
                {chatBusy && <div className="text-sm text-slate-400">Đang trả lời…</div>}
              </div>
              <div className="flex gap-2">
                <input
                  value={chatInput}
                  onChange={(e) => setChatInput(e.target.value)}
                  onKeyDown={(e) => { if (e.key === 'Enter') sendChat(); }}
                  placeholder="Nhập câu hỏi về bệnh, cách xử lý…"
                  className="flex-1 rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-emerald-500 focus:outline-none"
                />
                <button onClick={sendChat} disabled={chatBusy}
                  className="rounded-lg bg-emerald-600 px-4 py-2 text-sm font-medium text-white hover:bg-emerald-700 disabled:opacity-50">
                  Gửi
                </button>
              </div>
            </div>
          )}
        </section>
      )}
    </main>
  );
}
