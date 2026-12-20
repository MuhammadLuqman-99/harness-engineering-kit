# Harness Engineering Kit

[**English**](README.md) · [Pemasangan](#pemasangan) · [Kajian](research/README.md) · [Panduan ejen AI](AGENTS.md) · [Lesen MIT](LICENSE)

Bagaimana ejen seterusnya boleh tahu apa yang sudah disahkan oleh ejen sebelumnya? Kit ini menggabungkan alat semakan Git dengan eksperimen terbuka yang boleh anda ulang dalam projek sendiri.

## Struktur kajian

```mermaid
flowchart TD
    A["Pengalaman Kerja"] --> C["Prinsip Umum"]
    B["Kesilapan Ejen Berulang"] --> C
    D["Kajian Akademik"] --> C
    C --> E["Harness Engineering Kit"]
    E --> F["Maklum Balas Komuniti"]
    E --> G["Ejen AI Lain"]
    F --> C
    E --> H["Eksperimen Tempatan"]
    H --> I["Aliran Kerja Lebih Baik"]
    H --> J["Semakan Lebih Tepat"]

    classDef source fill:#E8F0FB,stroke:#7094C4,color:#15365E
    classDef research fill:#D1F5E5,stroke:#36977A,color:#104A3A
    classDef kit fill:#113047,stroke:#4EACB4,color:#FFFFFF,stroke-width:2px
    classDef outcome fill:#FFF0D9,stroke:#CE9442,color:#683F0F
    class A,B,D source
    class C,H research
    class E kit
    class F,G,I,J outcome
```

## Terokai kajian

Saya ambil persoalan daripada pengalaman kerja dan bahan bacaan, kemudian bina semula situasi yang gagal dengan data rekaan. Anda boleh menguji idea yang sama tanpa akses kepada tempat kerja atau sistem asal.

| Kajian | Bukti | Bahan |
| --- | --- | --- |
| **01** · [Bolehkah keputusan semakan lama dipercayai?](research/01-evidence-reuse/README.md) | 15 kes rekaan. Dalam setiap aliran kerja, satu kegagalan terlepas kerana input yang tidak direkodkan. | [Kod](research/01-evidence-reuse/replay.py) · [Keputusan](research/01-evidence-reuse/results.json) |
| **02** · [Adakah maklumat skop semakan membantu ejen seterusnya?](research/02-handoff-context/README.md) | Cadangan perbandingan tiga format serahan tugas. Belum ada keputusan model. | [Protokol](research/02-handoff-context/README.md#prepare-a-comparison) |

**Cuba bersama ejen AI anda.** Berikan [panduan ejen](AGENTS.md) dan [katalog JSON](research/index.json), kemudian minta ejen menyesuaikan satu kajian dengan semakan sedia ada. Contoh laporan hanya memerlukan Python.

[Kongsi hasil atau contoh yang menyangkal dapatan](https://github.com/MuhammadLuqman-99/harness-engineering-kit/issues/new?template=replication.yml) · [Cadangkan soalan](https://github.com/MuhammadLuqman-99/harness-engineering-kit/issues/new?template=research.yml) · [Baca sumber](docs/research.md)

<details>
<summary>Di mana kita patut membetulkan kesilapan berulang?</summary>

![Lima lapisan untuk mengurangkan kesilapan berulang](docs/layers.svg)

Rajah ini olahan saya daripada pembentangan [Lauren Tan](https://ai.engineer/code/2026/talks/lauren-tan). Prinsip membaiki kerosakan kecil seawal mungkin datang daripada [The Pragmatic Programmer](https://pragprog.com/tips/). Lihat [nota bacaan](docs/research.md) untuk sumber dan batas setiap idea.

</details>

## Pemasangan

Sediakan Git dan Python 3.9 atau lebih baharu. Tiada pakej Python tambahan diperlukan. Buka Terminal dalam projek Git yang hendak disediakan. Semak skrip yang dimuat turun sebelum menjalankannya.

```sh
git clone https://github.com/MuhammadLuqman-99/harness-engineering-kit.git "$HOME/harness-engineering-kit"
python3 -I "$HOME/harness-engineering-kit/harness.py" init . --agents
cd "$(git rev-parse --show-toplevel)"
python3 -I .harness/run.py resume
```

Arahan pertama hanya perlu sekali pada setiap komputer. Ulang tiga arahan seterusnya dalam projek lain. Pemasang menambah folder `.harness/`. Pilihan `--agents` turut menyediakan `AGENTS.md` dan `CLAUDE.md` jika belum ada. Fail sedia ada dikekalkan. Jika projek sudah ada panduan ejen, tambahkan pautan ke `.harness/README.md` dalam panduan itu.

## Gunakan semakan projek sendiri

Gantikan bahagian dalam kurungan sudut termasuk simbolnya. Gunakan nama ringkas yang unik. Anda boleh mendaftarkan beberapa semakan.

```text
python3 -I .harness/run.py add <nama> -- <program> <argumen>
python3 -I .harness/run.py verify
```

Semak dahulu `.harness/run.py` dan `.harness/checks.json`. Program tersebut berjalan dengan akses pengguna semasa dari akar repo. Jangan masukkan rahsia dalam nama atau argumen. Arahan disimpan sebagai senarai argumen. Jika perlu menukar direktori atau menggunakan paip, daftarkan skrip projek yang sudah disemak.

| Selepas `python3 -I .harness/run.py` | Fungsi |
|---|---|
| `resume` | Baca branch, commit, fail yang berubah serta hasil semakan terakhir pada komputer ini. |
| `guard` | Cari penanda konflik pada kandungan yang dipilih untuk commit. |
| `guard --all` | Semak keseluruhan indeks Git. |
| `check -- <arahan>` | Jalankan satu arahan tanpa mendaftarkannya. |
| `verify` | Semak indeks dan jalankan arahan projek mengikut urutan sehingga ada yang gagal. Jika tiada arahan didaftarkan, kod keluar ialah 2. |
| `hook install` | Pasang semakan asas sebelum commit untuk semua worktree repo ini. |
| `hook remove` | Buang hook jika masih sama dengan versi pemasang. |

Hook ini pilihan pengguna. Ia menggunakan salinan tetap semakan konflik dan tidak menjalankan arahan dalam `checks.json`. Hook sedia ada tidak ditindih. Gunakan CI untuk pengesahan berasingan.

## Bila bertukar alat atau komputer

Commit folder `.harness/` dan panduan ejen yang sesuai. Klon projek pada komputer baharu, sediakan kebergantungan projek dan jalankan `resume`. Pasang semula hook jika perlu. Gunakan checkout yang sama untuk menyambung suntingan yang belum dikomit.

Keputusan terakhir hanya disimpan dalam direktori metadata Git bagi worktree tersebut. Rekod mengandungi nama semakan, status, cap jari fail dan kod keluar jika ada. Kandungan chat dan output arahan tidak disimpan oleh kit. Pada komputer baharu, jalankan semula semakan. Jika tujuan kerja hanya disebut dalam chat, nyatakan tujuan itu semasa bertukar alat.

**PASS** hanya meliputi semakan yang dijalankan. **FAIL** menandakan kegagalan atau konfigurasi semakan kosong. **INCOMPLETE** menandakan proses tidak selesai. **CHANGED** menandakan input berubah sewaktu semakan berjalan. **STALE** bermaksud cap jari lama tidak lagi sepadan. Tiada keputusan memberi kebenaran untuk menerbitkan perubahan.

Semakan konflik melangkau fail melebihi 2 MiB, pautan simbolik, submodul dan fail yang mengandungi bait sifar. Cap jari bergantung pada kandungan fail yang kelihatan kepada Git. Ia tidak mengesan semua perubahan persekitaran, perkhidmatan luar atau kebergantungan yang diabaikan Git. [Had teknikal dan cara naik taraf](README.md#boundaries).

## Kajian seterusnya

Sebelum menambah peraturan, cari kegagalan yang boleh diulang, satu keadaan sah yang mesti terus berfungsi dan cara mengukur kesan perubahan. [Kaedah kajian](docs/studies.md) menerangkan cara membandingkan hasil pada tugasan yang sama.

Dibangunkan oleh [Muhammad Luqman](https://github.com/MuhammadLuqman-99).
