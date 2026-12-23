| Method | Endpoint | Fungsi | Akses |
|---|---|---|---|
| POST | /api/register, /api/login | Akun | Umum |
| GET | /api/tempat, /api/tempat/{id}, /api/tempat/{id}/grade | Daftar, detail, grade | Umum |
| POST, PUT, DELETE | /api/tempat, /api/tempat/{id} | Kelola tempat | Admin |
| POST, PUT, DELETE | /api/tempat/{id}/ulasan | Ulasan sendiri | Login |
| POST, GET | /api/tempat/{id}/favorit, /api/favorit | Favorit | Login |
| GET | /api/laporan, /api/laporan.csv, /api/audit | Laporan dan audit | Admin |

## Risiko keamanan dan mitigasi
1. SQL injection: semua query lewat ORM.
2. Kebocoran password: di-hash PBKDF2 dengan salt, tidak dicatat di log.
3. XSS: teks di-escape atau dipasang lewat textContent.
4. Keterbatasan yang masih ada: nama di chat tidak diverifikasi server, login tanpa pembatas percobaan, root XAMPP tanpa password. Mitigasi lanjutan: token di WebSocket, rate limit, user database khusus.

## Lighthouse (isi setelah diuji, throttling Fast 3G)
| Metrik | CSR | SSR |
|---|---|---|
| First Contentful Paint | | |
| Largest Contentful Paint | | |
| Performance Score | | |
