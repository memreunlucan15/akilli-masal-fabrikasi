"""Masal anlatımı için Supertonic 3 modelini tarayıcıya uygun boyuta küçültür (~404 MB -> ~110 MB).

Gerekenler (bir kez):  pip install supertonic onnx onnxruntime numpy
Model önce supertonic paketiyle indirilmiş olmalı (~/.cache/supertonic3).
Kullanım:  python tools/model_kucult.py
Çıktı: docs/ses/model/  (uygulama bu klasörden indirir)

- text_encoder ve vector_estimator: dinamik int8 (Conv + MatMul, kanal başına ölçek).
- duration_predictor ve vocoder: yalnızca ağırlıklar int8 saklanır, çalışırken float'a döner.
  Vocoder dinamik int8'e dayanmıyor (ses gürültüye dönüyor), bu yüzden ayrı yöntem.
Lisans: model OpenRAIL-M; LICENSE dosyası modelle birlikte kopyalanır.
"""
import os, shutil
import numpy as np, onnx
from onnx import numpy_helper, helper
from onnxruntime.quantization import quantize_dynamic, QuantType

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.expanduser("~/.cache/supertonic3")
OUT = os.path.join(ROOT, "docs", "ses", "model")

def weight_only(src, dst):
    m = onnx.load(src)
    users = {}
    for n in m.graph.node:
        for k, x in enumerate(n.input):
            users.setdefault(x, []).append((n, k))
    new = []
    for init in list(m.graph.initializer):
        a = numpy_helper.to_array(init)
        us = users.get(init.name, [])
        if a.dtype != np.float32 or a.size < 4096 or a.ndim < 2 or not us:
            continue
        if not all(n.op_type in ("Conv", "MatMul", "ConvTranspose", "Gemm") and k == 1 for n, k in us):
            continue
        op = us[0][0].op_type
        axis = 0 if op == "Conv" else 1 if op == "ConvTranspose" else a.ndim - 1
        red = tuple(i for i in range(a.ndim) if i != axis)
        s = np.max(np.abs(a), axis=red) / 127.0
        s[s == 0] = 1e-8
        shp = [1] * a.ndim; shp[axis] = -1
        q = np.clip(np.round(a / s.reshape(shp)), -127, 127).astype(np.int8)
        m.graph.initializer.remove(init)
        m.graph.initializer.extend([numpy_helper.from_array(q, init.name + "_q"), numpy_helper.from_array(s.astype(np.float32), init.name + "_s"),
                                    numpy_helper.from_array(np.zeros_like(s, dtype=np.int8), init.name + "_z")])
        new.append(helper.make_node("DequantizeLinear", [init.name + "_q", init.name + "_s", init.name + "_z"], [init.name], axis=axis))
    for n in reversed(new):
        m.graph.node.insert(0, n)
    onnx.save(m, dst)

def main():
    os.makedirs(OUT, exist_ok=True)
    for n in ("text_encoder", "vector_estimator"):
        quantize_dynamic(f"{SRC}/onnx/{n}.onnx", f"{OUT}/{n}.onnx", weight_type=QuantType.QUInt8,
                         op_types_to_quantize=["MatMul", "Gemm", "Conv"], per_channel=True)
    for n in ("duration_predictor", "vocoder"):
        weight_only(f"{SRC}/onnx/{n}.onnx", f"{OUT}/{n}.onnx")
    for f in ("onnx/tts.json", "onnx/unicode_indexer.json", "voice_styles/F2.json", "LICENSE"):
        shutil.copy(f"{SRC}/{f}", OUT)
    for f in sorted(os.listdir(OUT)):
        print(f, os.path.getsize(os.path.join(OUT, f)))
    print("Boyutlar değiştiyse index.html içindeki NV_PARTS listesini güncelleyin.")

if __name__ == "__main__":
    main()
