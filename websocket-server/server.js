import express from "express";
import { createServer } from "node:http";
import { fileURLToPath } from "node:url";
import { WebSocketServer } from "ws";
import { halaman, kartu } from "../frontend/public/render.js";

const API = process.env.API_URL || "http://127.0.0.1:8000";
const dir = fileURLToPath(new URL("../frontend/public", import.meta.url));
const app = express();
app.use(express.static(dir));
app.get("/csr", (_, res) => res.sendFile(dir + "/csr.html"));
app.get("/ssr", async (_, res) => {
  try {
    const r = await fetch(API + "/api/tempat");
    if (!r.ok) throw new Error();
    res.send(halaman("Daftar tempat (SSR)", kartu(await r.json())));
  } catch {
    res.status(502).send(halaman("Daftar tempat (SSR)", "<p>Data gagal diambil. Pastikan backend menyala.</p>"));
  }
});

const server = createServer(app);
const wss = new WebSocketServer({ server, maxPayload: 1024 });
const riwayat = [];
const jam = () => new Date().toLocaleTimeString("id-ID", { hour12: false });
const siar = (data) => wss.clients.forEach((c) => c.readyState === 1 && c.send(JSON.stringify(data)));
const online = () => siar({ tipe: "online", jumlah: wss.clients.size });

wss.on("connection", (ws) => {
  ws.send(JSON.stringify({ tipe: "riwayat", data: riwayat }));
  online();
  ws.on("message", (raw) => {
    try {
      const { nama, teks } = JSON.parse(raw);
      if (!teks?.trim()) return;
      const pesan = { waktu: jam(), nama: String(nama || "Tamu").slice(0, 30), teks: String(teks).slice(0, 200) };
      riwayat.push(pesan);
      if (riwayat.length > 50) riwayat.shift();
      siar({ tipe: "chat", data: pesan });
    } catch {
      ws.send(JSON.stringify({ tipe: "error", pesan: "Format pesan salah" }));
    }
  });
  ws.on("close", online);
});

setInterval(async () => {
  try {
    const data = await (await fetch(API + "/api/tempat")).json();
    if (!data.length) return;
    const t = data[Math.floor(Math.random() * data.length)];
    const status = ["Sepi", "Sedang", "Ramai"][Math.floor(Math.random() * 3)];
    siar({ tipe: "status", teks: `[${jam()}] ${t.nama}: ${status} (simulasi)` });
  } catch {
    siar({ tipe: "status", teks: `[${jam()}] Backend tidak terhubung` });
  }
}, 5000);

server.listen(3000, () => console.log("Buka http://localhost:3000"));
