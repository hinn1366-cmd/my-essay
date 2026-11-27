(function () {
  const app = document.getElementById("app");
  const API = app.dataset.api;
  const CLOSE = app.dataset.close;
  const DAYS = parseInt(app.dataset.days, 10);
  const $ = (id) => document.getElementById(id);
  const el = {
    col: $("col"), start: $("start"), end: $("end"), ma: $("ma"), rows: $("rows"),
    showMa: $("showMa"), showRef: $("showRef"),
    startVal: $("startVal"), endVal: $("endVal"), maVal: $("maVal"),
  };

  let timer = null, seq = 0;

  function syncLabels() {
    el.startVal.textContent = el.start.value;
    el.endVal.textContent = el.end.value;
    el.maVal.textContent = el.ma.value;
  }

  function schedule() {
    syncLabels();
    clearTimeout(timer);
    timer = setTimeout(load, 150);
  }

  async function load() {
    const my = ++seq;
    const qs = new URLSearchParams({
      col: el.col.value, start: el.start.value, end: el.end.value, ma: el.ma.value,
      rows: el.rows.value, show_ma: el.showMa.checked ? "1" : "0", show_ref: el.showRef.checked ? "1" : "0",
    });
    $("status").textContent = "Đang cập nhật...";
    try {
      const res = await fetch(API + "?" + qs.toString());
      if (!res.ok) throw new Error("Lỗi " + res.status);
      const d = await res.json();
      if (my !== seq) return; // đã có yêu cầu mới hơn
      const keys = Object.keys(d.summary);
      $("summary").innerHTML =
        "<table class='tbl'><thead><tr><th>" + keys[0] + "</th>" +
        keys.slice(1).map((k) => "<th>" + k + "</th>").join("") + "</tr></thead><tbody><tr><td>" +
        d.summary[keys[0]] + "</td>" +
        keys.slice(1).map((k) => "<td>" + d.summary[k] + "</td>").join("") + "</tr></tbody></table>";
      $("table").innerHTML = d.table;
      const shown = el.rows.value === "0" ? d.n_rows : Math.min(parseInt(el.rows.value, 10), d.n_rows);
      $("tableNote").textContent = "Hiển thị " + shown + " / " + d.n_rows + " ngày trong khoảng đã chọn.";
      $("chart").src = "data:image/png;base64," + d.chart;
      $("status").textContent = "";
    } catch (e) {
      $("status").textContent = "Không tải được dữ liệu: " + e.message;
    }
  }

  // Giữ cho "từ ngày" không vượt quá "đến ngày"
  el.start.addEventListener("input", () => {
    if (+el.start.value > +el.end.value) el.end.value = el.start.value;
    schedule();
  });
  el.end.addEventListener("input", () => {
    if (+el.end.value < +el.start.value) el.start.value = el.end.value;
    schedule();
  });
  [el.col, el.ma, el.rows, el.showMa, el.showRef].forEach((e) => e.addEventListener("input", schedule));

  $("reset").addEventListener("click", () => {
    el.col.value = CLOSE; el.start.value = 1; el.end.value = DAYS; el.ma.value = 20;
    el.rows.value = "15"; el.showMa.checked = true; el.showRef.checked = true;
    syncLabels();
    load();
  });

  syncLabels();
  load();
})();
