(function () {
  const apis = document.getElementById("apis").dataset;
  const $ = (id) => document.getElementById(id);

  function show(box, ok, html) {
    box.className = "result" + (ok ? "" : " err");
    box.innerHTML = html;
  }
  function esc(s) {
    return String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  }
  async function post(url, body) {
    const res = await fetch(url, {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
    });
    const data = await res.json();
    return { ok: res.ok, data };
  }

  $("bmiForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const out = $("bmiOut");
    try {
      const { ok, data } = await post(apis.bmi, { cao: $("bmiCao").value, nang: $("bmiNang").value });
      if (!ok) return show(out, false, esc(data.error));
      show(out, true, "BMI = <b>" + data.bmi + "</b> kg/m² | Phân loại: <b>" + esc(data.category) +
        "</b> | Nguy cơ sức khỏe: <b>" + esc(data.risk) + "</b>");
    } catch (err) { show(out, false, "Không kết nối được máy chủ."); }
  });

  $("predForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const out = $("predOut");
    try {
      const { ok, data } = await post(apis.predict, { cao: $("pCao").value, nang: $("pNang").value, tuoi: $("pTuoi").value });
      if (!ok) return show(out, false, esc(data.error));
      let html = "BMI = <b>" + data.bmi + "</b> (" + esc(data.category) + ")<br>Cholesterol dự đoán = <b>" + data.chol + "</b>";
      if (data.note) html += "<br><span style='color:#b36b00'>" + esc(data.note) + "</span>";
      show(out, true, html);
    } catch (err) { show(out, false, "Không kết nối được máy chủ."); }
  });
})();
