import { kartu } from "/render.js";

const API = "http://localhost:8000/api";
const $ = (id) => document.getElementById(id);
const user = JSON.parse(sessionStorage.getItem("user") || "null");
const admin = user?.role === "admin";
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
const isiList = (id, teks) => $(id).replaceChildren(...teks.map((t) => Object.assign(document.createElement("li"), { textContent: t })));

// Menu sesuai peran
document.querySelectorAll(".admin").forEach((el) => { el.hidden = !admin; });
document.querySelectorAll(".anggota").forEach((el) => { el.hidden = !user; });
$("menuLogin").hidden = Boolean(user);
$("siapa").textContent = user ? "👤 " + user.username : "👤 Tamu";
$("keluar").onclick = (e) => { e.preventDefault(); sessionStorage.clear(); location.href = "/login.html"; };

async function muat() {
  const fav = location.hash === "#favorit" && user;
  const q = new URLSearchParams([...new FormData($("cari"))].filter(([, v]) => v));
  const data = await api(fav ? "/favorit" : "/tempat?" + q);
  $("judul").textContent = fav ? "Tempat favoritmu" : "Rekomendasi tempat";
  $("daftar").innerHTML = kartu(data);
  isiList("daftarId", data.map((t) => `ID ${t.id}: ${t.nama}`));
}

async function dashboard() {
  const l = await api("/laporan");
  $("nTempat").textContent = l.jumlah_tempat;
  $("nUser").textContent = l.jumlah_pengguna;
  $("nUlasan").textContent = l.jumlah_ulasan;
  const a = await api("/audit");
  const aktivitas = a.riwayat.filter((r) => !r.endpoint.startsWith("GET")).slice(0, 5)
    .map((r) => `${r.endpoint} (${r.status}), ${r.waktu.replace("T", " ")}`);
  isiList("aktivitas", aktivitas.length ? aktivitas : ["Belum ada perubahan data terbaru"]);
}

function buka() {
  let h = location.hash.slice(1) || "beranda";
  if (!admin && ["dashboard", "kelola", "laporan"].includes(h)) h = "beranda";
  document.querySelectorAll("[data-hal]").forEach((el) => { el.hidden = !el.dataset.hal.split(" ").includes(h); });
  document.querySelectorAll("aside a").forEach((a) => a.classList.toggle("aktif", a.hash === "#" + h));
  $("detail").hidden = true;
  aman(h === "dashboard" ? dashboard : muat)();
}
window.addEventListener("hashchange", buka);

async function detail(id) {
  const t = await api("/tempat/" + id);
  dipilih = id;
  $("detail").hidden = false;
  $("nama").textContent = `${t.nama} (ID ${t.id})`;
  $("maps").href = "https://www.google.com/maps/search/?api=1&query=" + encodeURIComponent(t.nama + " " + t.alamat);
  $("ulasan").replaceChildren(...t.ulasan.map((u) => Object.assign(document.createElement("li"), { textContent: `${u.rating}/5: ${u.komentar}` })));
  $("grade").textContent = "Menilai...";
  $("detail").scrollIntoView({ behavior: "smooth" });
  const g = await api(`/tempat/${id}/grade`);
  $("grade").textContent = `Grade ${g.grade} (${g.similarity_score}). ${g.notes}`;
}

$("cari").onsubmit = aman(muat);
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

// Obrolan WebSocket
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

buka();
