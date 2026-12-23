# PRD NugasYuk
**Latar belakang:** mahasiswa sering bingung mencari tempat mengerjakan tugas.
**Permasalahan:** informasi WiFi, colokan, dan harga tidak terkumpul di satu tempat.
**Tujuan:** membantu memilih tempat sesuai kebutuhan dan anggaran.
**Target pengguna:** mahasiswa dan admin pengelola data.
**Functional:** daftar/login; cari, filter, urutkan; detail dan grade; ulasan; favorit; CRUD tempat (admin); laporan; audit log; chat real-time.
**Non-functional:** password di-hash; validasi backend; tetap berjalan saat evaluator gagal.
**Ruang lingkup:** web lokal. **Batasan:** tanpa peta, foto, reservasi; status ramai dan AI adalah simulasi.
**Alasan database:** data saling berelasi dan butuh integritas (FK, unique); MariaDB tersedia di XAMPP.

## Use case
```mermaid
flowchart LR
M[Mahasiswa] --> A(Cari tempat) & B(Ulasan) & C(Favorit) & D(Chat)
Ad[Admin] --> E(Kelola tempat) & F(Laporan) & G(Audit log)
```
## Class diagram
```mermaid
classDiagram
class Service{-repo +register() +daftar() +simpan_ulasan()}
class Repository{+get() +save() +delete()}
class IRanking{<<interface>> +urutkan()}
class IReportGenerator{<<interface>> +generate()}
class IDataExporter{<<interface>> +export()}
class IAIEvaluator{<<interface>> +evaluate()}
class ILogTracker{<<interface>> +record_log() +get_frequency_by_status()}
IRanking <|.. Termurah
IRanking <|.. RatingTertinggi
IRanking <|.. PalingCocok
IReportGenerator <|.. ReportGenerator
IDataExporter <|.. CsvExporter
IAIEvaluator <|.. MockAIEvaluator
IAIEvaluator <|.. RuleBasedEvaluator
ILogTracker <|.. MemoryLogTracker
Service --> Repository
Service --> IRanking
EvaluationService --> IAIEvaluator
```
## ERD
```mermaid
erDiagram
users{int id PK string username string password_hash string role}
tempat{int id PK string nama string alamat string jam_buka int harga bool wifi bool colokan}
ulasan{int id PK int user_id FK int tempat_id FK int rating string komentar}
favorit{int user_id PK,FK int tempat_id PK,FK}
audit_log{int id PK string ip_address string endpoint int status_code datetime waktu}
users ||--o{ ulasan : menulis
tempat ||--o{ ulasan : punya
users ||--o{ favorit : menyimpan
tempat ||--o{ favorit : disimpan
```
