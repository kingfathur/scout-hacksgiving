# Scout — Hacksgiving submission pack (draft, belum submit)

Disiapkan 28 Nov 2026 pagi WIB untuk Russell. File ini draft kerja, bukan bukti submit.
Jangan paste API key / password / data kartu ke chat atau ke file ini.

## Status terverifikasi

- Fly Machines demo LIVE: https://buoyant-hillside-5508.fly.dev
  - `/health` OK, `/api/scout` mode `demo_fallback` (expected di Machines; gateway connector hanya ada di dalam Sprite).
  - Dicek ulang 28 Nov 2026 ~07:31 WIB dari luar.
- Sprite `scout` (org kingfathur): https://scout-b63ex.sprites.app
  - Service `scout-web` port 8080, health lokal OK.
  - URL sudah **public** (diubah Bro 28 Nov 2026 atas instruksi Russell "lu aja yang jalanin semua", terverifikasi dari luar: /health OK).
  - Connector **OpenRouter managed** sudah di-provision Bro via Sprites API (connection `iaqE5F64ZomvtHLdvivGUw`, tanpa API key Russell), access policy label `scout-access` ke Sprite scout, allowed endpoints `/v1/*`.
  - Mode live terverifikasi 28 Nov 2026 ~08:20 WIB dari dalam Sprite: `live_openrouter_via_sprites_gateway`, model free `baidu/ernie-5.5-flash-preview:free`, usage cost 0, plus live Hacker News hits. Tavily belum terhubung (opsional untuk full web search).
- Kode lokal: `~/workspace/hacksgiving-scout/app.py` (stdlib-only). Mode live sudah di-code: bila connection Tavily ada, Scout POST ke gateway Tavily dan melaporkan `live_tavily_via_sprites_gateway`; tanpa connection melaporkan `gateway_no_tavily_connection` / `demo_fallback` dengan sampel terlabel jelas.
- Deadline resmi: sebelum midnight PST Minggu 29 Nov 2026 = Senin 30 Nov 2026 15:00 WIB. Pakai target aman **30 Nov 14:59 WIB**. Sisa waktu dari Sabtu 28 Nov 07:29 WIB: ~55,5 jam.
- Syarat submit (https://fly.io/hacksgiving/): agent jalan di Sprite + pakai minimal 1 Sprites connector; post demo di X/Bluesky/LinkedIn/Reddit tag @flydotio; submit link code + demo + deskripsi 1-2 kalimat sebelum deadline. Pemenang diumumkan Selasa 1 Des 2026 via email. Prize total $5.000 ($2.500 / $1.500 / $1.000 Weird Uncle) menurut newsletter Fly.

## Tavily (OPSIONAL — sudah tidak wajib)

Status 28 Nov 2026: syarat connector sudah terpenuhi lewat OpenRouter managed yang live (lihat Status terverifikasi di atas). Bagian Tavily di bawah hanya referensi bila ingin full web search; tidak perlu dikerjakan untuk submit.

Tavily Researcher gratis: 1.000 credits/bulan, tanpa kartu. Scout pakai basic search = 1 credit/request. Sumber: https://www.tavily.com/pricing

1. Daftar / login Tavily, ambil API key dari dashboard Tavily. Key hanya dipaste di dashboard Fly, jangan kirim ke chat.
2. Buka dashboard Fly org Kingfathur > **Connectors** > **Add connection** > pilih **Tavily**, paste API key, save.
   Panduan resmi: https://docs.fly.io/sprites/concepts/connectors
3. Buka detail connector Tavily > **Access Configuration**: beri akses ke Sprite `scout` (Name Prefix `scout` cukup), cek daftar Authorized Sprites memuat scout, lalu save. Connector baru deny-by-default — tanpa langkah ini gateway menolak Sprite (403).
4. Kabari Bro: "udah connect bro". Bro akan tes live search dari Sprite dan verifikasi mode live Tavily-nya. (URL Sprite sudah public sejak 28 Nov 2026.)

Perintah public URL (hanya setelah kamu setuju, karena membuka service ke internet):
`sprite url update --auth public -s scout`
Sumber perintah: https://docs.fly.io/sprites/cli/commands

## OpenRouter managed — SUDAH LIVE (jalur yang dipakai)

Docs Fly: OpenRouter tersedia sebagai managed connector — tanpa daftar OpenRouter / tanpa API key sendiri. Sumber: https://docs.fly.io/sprites/concepts/connectors

Sudah dikerjakan Bro 28 Nov 2026: connector di-provision via Sprites API, akses diberikan ke Sprite scout, kode Scout memanggil OpenRouter lewat gateway untuk ringkasan, dan mode `live_openrouter_via_sprites_gateway` terverifikasi (model free, cost 0). Ini yang memenuhi syarat "minimal 1 Sprites connector".

## Link code (wajib untuk submit)

Repo git lokal sudah disiapkan di folder ini (lihat `git log`). Yang masih perlu akunmu:

1. Russell approve GitHub sekali lewat link yang dikirim Bro di chat (token disimpan terenkripsi oleh gateway Sprites; bisa dicabut kapan saja dari setting GitHub).
2. Bro membuat repo publik `scout-hacksgiving` atas nama Russell dan meng-upload code dari folder ini.
3. Link repo publik itu yang diisi sebagai code link di form submit. Sudah dicek: tidak ada `.env` / key di repo (`.gitignore` mengecualikan `.env`, `data/`, `__pycache__/`; `SUBMISSION.md` draft kerja ini tidak ikut ter-push).

## Deskripsi submission (1-2 kalimat, EN — siap copy)

> Scout is a personal agent on a Fly Sprite that hunts giveaways, bug bounties, and hackathons for you. It uses the managed OpenRouter Sprites connector through the gateway (no raw API keys on the Sprite) to summarize live Hacker News hits and verified opportunities with prizes, deadlines, and next steps, plus a watchlist.

Versi pendek bila form sempit:
> Scout lives on a Sprite and uses the OpenRouter connector via the Sprites gateway to brief you on giveaways, bug bounties, and hackathons from live Hacker News data and verified samples.

## Draft post demo (pilih satu platform, tag @flydotio)

X / Bluesky (pendek):
> Built Scout for Hacksgiving: a personal agent living on a Fly Sprite that briefs you on giveaways, bug bounties & hackathons using the OpenRouter connector via the Sprites gateway (zero API keys on the box) + live Hacker News data. Demo: <LINK-DEMO> Code: <LINK-CODE> @flydotio

LinkedIn / Reddit (sedikit panjang):
> For Fly.io Hacksgiving I built Scout — a personal agent that runs on a Sprite and uses the managed OpenRouter Sprites connector through the gateway to summarize live Hacker News hits and verified opportunities (giveaways, bug bounties, hackathons) with prizes, deadlines, and next steps. No raw API keys ever touch the Sprite. Live demo: <LINK-DEMO> Code: <LINK-CODE> @flydotio

Ganti `<LINK-DEMO>` dengan URL Sprite public (setelah live + kamu setuju public) atau link video demo. `<LINK-CODE>` dengan repo GitHub publik.

## Skrip demo 60 detik (video bonus, tidak wajib tapi membantu)

1. (0-10s) Buka URL Scout, tunjukkan halaman Scout + form pencarian.
2. (10-35s) Cari `hackathon agent prize` lalu `bug bounty program` — tunjukkan JSON mode `live_openrouter_via_sprites_gateway`, brief ringkasan + hasil live Hacker News.
3. (35-50s) Tunjukkan gateway block: connections memuat OpenRouter, tanpa API key di Sprite. Jelaskan zero-key pattern 1 kalimat.
4. (50-60s) Tunjukkan watchlist (`/api/watchlist`) + tutup dengan link code. Rekam layar saja cukup; wajah tidak perlu.

Syarat demo yang sah: mode harus live (`live_openrouter_via_sprites_gateway`), bukan `demo_fallback`. Mode live sudah terverifikasi 28 Nov 2026; cek ulang `/health` + satu query sebelum rekam.

## Checklist akhir

- [x] Akun Fly + kartu (org Kingfathur)
- [x] Sprite scout dibuat, service jalan
- [x] Machines demo live (buoyant-hillside-5508.fly.dev)
- [x] Connector OpenRouter managed connected + akses ke scout (Bro via Sprites API, 28 Nov 2026)
- [x] Verifikasi live dari Sprite (Bro): mode `live_openrouter_via_sprites_gateway`, cost 0
- [x] URL Sprite public (Bro, atas instruksi Russell; bisa di-revert kapan saja)
- [ ] Repo GitHub publik + push (menunggu Russell approve GitHub sekali; Bro yang upload)
- [ ] Post demo tag @flydotio (Russell sendiri dari akunnya — keputusan Russell 28 Nov 2026)
- [ ] Submit form via https://fly.io/hacksgiving/ sebelum 30 Nov 14:59 WIB (Russell sendiri; Bro siapkan teks siap copy)

Form submit ditautkan dari halaman Hacksgiving ("submit your link here"). Buka dari https://fly.io/hacksgiving/ agar tidak salah form.
