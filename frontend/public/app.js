import { kartu } from "/render.js";

const API = "http://localhost:8000/api";
const $ = (id) => document.getElementById(id);
let user = JSON.parse(sessionStorage.getItem("user") || "null");
let dipilih = null;

async function api(path, method = "GET", body) {
  const headers = { "Content-Type": "application/json" };
  if (user) headers.Authorization = "Bearer " + user.token;
  const r = await fetch(API + path, { method, headers, body: body && JSON.stringify(body) });
  const data = r.status === 204 ? null : await r.json();
  if (!r.ok) throw new Error(Array.isArray(data.detail) ? "Isian tidak valid: " + data.detail.map((d) => d.loc.at(-1)).join(", ") : data.detail);
  return data;
}
const aman = (fn) => async (e) => {
  e?.preventDefault();
  try { $("info").textContent = ""; await fn(e); }
  catch (err) { $("info").textContent = err.message; alert(err.message); }
};

async function muat() {
  const q = new URLSearchParams([...new FormData($("cari"))].filter(([, v]) => v));
  $("daftar").innerHTML = kartu(await api("/tempat?" + q));
  $("admin").hidden = user?.role !== "admin";
  if (user?.role === "admin") {
    const l = await api("/laporan");
    $("statistik").textContent = `Jumlah tempat: ${l.jumlah_tempat}. Teratas: ${l.peringkat[0]?.nama || "-"}`;
  }
}

async function detail(id) {
  const t = await api("/tempat/" + id);
  dipilih = id;
  $("detail").hidden = false;
  $("nama").textContent = `${t.nama} (ID ${t.id})`;
  $("maps").href = "https://www.google.com/maps/search/?api=1&query=" + encodeURIComponent(t.nama + " " + t.alamat);
  $("ulasan").replaceChildren(...t.ulasan.map((u) => Object.assign(document.createElement("li"), { textContent: `${u.rating}/5: ${u.komentar}` })));
  $("grade").textContent = "Menilai...";
  const g = await api(`/tempat/${id}/grade`);
  $("grade").textContent = `Grade ${g.grade} (${g.similarity_score}). ${g.notes}`;
}

$("akun").onsubmit = aman(async (e) => {
  const body = Object.fromEntries(new FormData(e.target));
  if (e.submitter.value === "register") await api("/register", "POST", body);
  user = await api("/login", "POST", body);
  sessionStorage.setItem("user", JSON.stringify(user));
  $("info").textContent = "Masuk sebagai " + user.username;
  await muat();
});
$("keluar").onclick = () => { sessionStorage.clear(); location.reload(); };
$("cari").onsubmit = aman(muat);
$("fav").onclick = aman(async () => { $("daftar").innerHTML = kartu(await api("/favorit")); });
$("daftar").onclick = aman(async (e) => { if (e.target.dataset.id) await detail(e.target.dataset.id); });
$("simpan").onclick = aman(async () => alert((await api(`/tempat/${dipilih}/favorit`, "POST")).favorit ? "Disimpan" : "Dihapus dari favorit"));
$("formUlasan").onsubmit = aman(async (e) => {
  const f = new FormData(e.target);
  await api(`/tempat/${dipilih}/ulasan`, e.submitter.value, { rating: Number(f.get("rating")), komentar: f.get("komentar") });
  await detail(dipilih);
  await muat();
});
$("hapusUlasan").onclick = aman(async () => { await api(`/tempat/${dipilih}/ulasan`, "DELETE"); await detail(dipilih); await muat(); });
$("formTempat").onsubmit = aman(async (e) => {
  const f = new FormData(e.target);
  const id = f.get("id");
  const body = { ...Object.fromEntries(f), harga: Number(f.get("harga")), wifi: f.has("wifi"), colokan: f.has("colokan") };
  delete body.id;
  await api("/tempat" + (id ? "/" + id : ""), id ? "PUT" : "POST", body);
  e.target.reset();
  await muat();
});
$("hapus").onclick = aman(async () => { await api("/tempat/" + Number($("idHapus").value), "DELETE"); await muat(); });
$("lapor").onclick = aman(async () => { $("hasil").textContent = JSON.stringify(await api("/laporan"), null, 2); });
$("audit").onclick = aman(async () => { $("hasil").textContent = JSON.stringify(await api("/audit"), null, 2); });

const tulis = (p) => {
  $("chat").append(Object.assign(document.createElement("div"), { textContent: `[${p.waktu}] ${p.nama}: ${p.teks}` }));
  $("chat").scrollTop = $("chat").scrollHeight;
};
const ws = new WebSocket(`ws://${location.host}`);
ws.onopen = () => { $("status").textContent = "Terhubung"; };
ws.onclose = () => { $("status").textContent = "Terputus, muat ulang halaman"; };
ws.onmessage = (e) => {
  const m = JSON.parse(e.data);
  if (m.tipe === "online") $("online").textContent = m.jumlah;
  if (m.tipe === "status") $("push").textContent = m.teks;
  if (m.tipe === "chat") tulis(m.data);
  if (m.tipe === "riwayat") m.data.forEach(tulis);
};
$("kirim").onsubmit = (e) => {
  e.preventDefault();
  if (ws.readyState !== 1) return;
  ws.send(JSON.stringify({ nama: user?.username, teks: new FormData(e.target).get("teks") }));
  e.target.reset();
};
aman(muat)();
