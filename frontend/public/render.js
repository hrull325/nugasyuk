export const esc = (s) => String(s).replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);

export const kartu = (data) => data.map((t) => `<article>
<h3>${esc(t.nama)}</h3>
<p>${esc(t.alamat)} | ${esc(t.jam_buka)}</p>
<p>Mulai Rp${Number(t.harga).toLocaleString("id-ID")}, rating ${esc(t.rating || "belum ada")}</p>
<p>${t.wifi ? "WiFi" : "Tanpa WiFi"}, ${t.colokan ? "ada colokan" : "tanpa colokan"}</p>
<button data-id="${Number(t.id)}">Detail</button></article>`).join("") || "<p>Belum ada tempat yang cocok.</p>";

export const halaman = (judul, isi) => `<!doctype html><html lang="id"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>${judul}</title>
<link rel="stylesheet" href="/style.css"></head><body><main><a href="/">Beranda</a><h1>${judul}</h1>${isi}</main></body></html>`;
