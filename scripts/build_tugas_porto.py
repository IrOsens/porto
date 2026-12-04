"""Regenerate the web slides and PPTX. Requires python-pptx and FFmpeg."""
from html import escape
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "tugas-porto"
SITE = "https://irosens.github.io/porto/"

PROJECTS = [
    ("Crossing the Road", "Maret 2025 · Proyek pribadi", "Solo developer. Merancang game kasual 3D, memprogram gerak karakter, dan membuat sistem kemunculan rintangan.", "crossing-road.mp4", "https://iroo.itch.io/crossing-the-road-project"),
    ("Precision Shooter", "Mei 2025 · Proyek ujian akhir", "Solo developer. Membuat prototipe FPS dengan fokus pada mekanik menembak dalam dua minggu.", "precision-shooter.mp4", "https://iroo.itch.io/project-uas"),
    ("Project Parkour-Shooter", "Mei 2025 · Proyek pribadi", "Solo developer. Mengembangkan proyek dari konsep hingga demo itch.io, dengan fokus pada pergerakan parkour dan sistem menembak.", "parkour-shooter.mp4", "https://iroo.itch.io/parkour-shooter"),
    ("Bathara Mask", "Januari 2026 · Global Game Jam Malang", "Lead 2D Artist dan Game Developer. Membuat aset pixel art dan membantu pemrograman gameplay selama game jam.", "ggj-2026.mp4", "https://globalgamejam.org/games/2026/bathara-mask-7"),
    ("Hidden Gem", "2025–2026 · Roblox / Lua", "Mengembangkan mekanik gameplay untuk LET’S PLAY INDONESIA, sebuah gim edukasi yang mengenalkan budaya Indonesia melalui eksplorasi.", "hidden-gem.mp4", "https://www.roblox.com/games/83942627805508/Hidden-Gem"),
    ("Lantai Tujuh", "2026 · COMPFEST 18", "Prototipe survival horror dari tim Rajin Menabung. Pemain mencari skripsi yang tertinggal sambil memecahkan teka-teki panel listrik dan menghemat daya senter.", "lantai-tujuh.mp4", "https://iroo.itch.io/compfest-18"),
    ("Fish and Monsters", "Losi Studio · Roblox", "Gim memancing dan menjelajahi pulau. Peran saya: UI Artist, Marketing, Assistant Programmer, dan QA.", "fish-and-monsters.png", "https://www.roblox.com/games/111385005478215/Fish-And-Monsters"),
    ("Hotel Anomaly", "Losi Studio · Roblox", "Gim survival horror tentang sif malam di hotel yang dihuni anomali. Peran saya: Marketing, Assistant Programmer, dan QA.", "hotel-anomaly.webm", "https://www.roblox.com/games/70575351571626/HOTEL-ANOMALY"),
    ("Spider Robot", "Raspberry Pi Pico / Pico W · Repository Program", "Robot laba-laba dengan 12 servo yang bisa berjalan, berputar, dan menjaga posisi badan tetap rata. Versi Pico W juga mendukung kendali via browser ponsel.", "spider-pico.mp4", "https://github.com/IrOsens/spider-pico"),
    ("Semester Terakhir", "Unity / C# · In Progress", "RPG berlatar kampus Indonesia dengan eksplorasi, misi, dan pertarungan bergelombang yang memakai mekanik mengetik.", "semester-terakhir.mp4", ""),
    ("Bot-Vera", "Unity · Puzzle pemrograman", "Susun kartu untuk menggerakkan robot di papan 8×8. Perbaiki program yang gagal dalam mode Stage atau rebut Root Key dari tiga bot dalam mode Versus.", "debug-grid.mp4", "https://iroo.itch.io/tugas-akhir"),
]

OPENING = [
    ("Tugas Portofolio", "Riovaldo Arion Darendra", [
        "Game Developer",
        "Mahasiswa tingkat akhir D4 Animasi · Universitas Negeri Malang · IPK 3,79",
        "Saya mengembangkan gim Roblox dan prototipe Unity, dengan fokus pada mekanik gameplay menggunakan Lua dan C#.",
    ]),
    ("Jenis portofolio", "Dua cara melihat karya saya", [
        "Playable Prototype — itch.io dan Roblox memberi akses ke karya yang dapat dicoba. Lantai Tujuh menunjukkan eksplorasi dan teka-teki, sementara Hidden Gem menggunakan gameplay untuk mengenalkan budaya Indonesia.",
        "Repository Program — repo Spider Robot menunjukkan kode firmware, dokumentasi kendali dan perakitan, serta demo robot. Semester Terakhir memperlihatkan perkembangan prototipe Unity yang masih dikerjakan.",
    ]),
]
CLOSING = [
    ("Evaluasi", "Kelebihan dan kekurangan", [
        "Kelebihan — Saya menampilkan demo proyek Unity, Roblox, dan robot. Pengunjung bisa mencoba Bot-Vera dan beberapa gim lain, serta melihat peran saya di proyek Losi Studio.",
        "Kekurangan — Beberapa proyek belum mencantumkan tanggal atau peran saya secara rinci. Fish and Monsters masih memakai gambar, dan Semester Terakhir masih dalam pengerjaan.",
    ]),
    ("Pengembangan", "Rencana perbaikan", [
        "Saya akan melengkapi tanggal, peran, dan kredit tim pada proyek yang belum memilikinya.",
        "Saya akan menambah cuplikan Fish and Monsters dan meminta orang lain mencoba gim untuk mendapat masukan.",
        "Saya akan memperbarui demo Semester Terakhir seiring pengerjaan dan melengkapi petunjuk di repo proyek yang saya bagikan.",
    ]),
    ("Penutup", "Terima Kasih", []),
]

def media_path(name):
    directory = "images" if name.endswith(".png") else "videos"
    return f"assets/{directory}/{name}"

def slides():
    for label, title, paragraphs in OPENING:
        yield label, title, paragraphs, "", ""
    for title, subtitle, description, media, link in PROJECTS:
        yield "Penjelasan karya", title, [subtitle, description], media, link
    for label, title, paragraphs in CLOSING:
        yield label, title, paragraphs, "", ""

def build_web(records):
    deck = []
    options = []
    for number, (label, title, paragraphs, media, link) in enumerate(records, 1):
        options.append(f'<option value="{number}" aria-label="{number} — {escape(title)}">{number:02} / {len(records):02}</option>')
        copy = "".join(f"<p>{escape(line)}</p>" for line in paragraphs)
        visual = ""
        layout = "closing" if title == "Terima Kasih" else "project" if media else "editorial"
        if number == 1:
            layout = "identity"
            visual = '<img src="../assets/gifs/brave_pXB9uLk9yq.gif" data-original="../assets/gifs/Discord_zO2DCow5np.gif" data-intro="../assets/gifs/brave_pXB9uLk9yq.gif" alt="Foto Riovaldo Arion Darendra" fetchpriority="high">'
        if media:
            source = "../" + media_path(media)
            if media.endswith(".png"):
                visual = f'<img src="{source}" alt="Gambar resmi {escape(title)}">'
            else:
                poster = f"posters/{Path(media).stem}.webp"
                visual = f'<video controls muted loop playsinline preload="none" poster="{poster}" data-src="{source}" aria-label="Demo {escape(title)}"></video>'
        if link:
            action = "Mainkan di itch.io" if title == "Bot-Vera" else "Buka repository" if "github.com" in link else "Buka halaman proyek"
            copy += f'<a class="action" href="{escape(link)}" target="_blank" rel="noopener">{action} ↗</a>'
        deck.append(f"""
        <section class="slide {layout}" id="slide-{number}" aria-labelledby="title-{number}">
          <div class="copy"><p class="label">{label}</p><h2 id="title-{number}" tabindex="-1">{escape(title)}<span class="title-echo" aria-hidden="true" data-title="{escape(title)}"></span><span class="title-loop" aria-hidden="true">{escape(title)}</span></h2>{copy}</div>
        {f'<div class="media">{visual}</div>' if visual else ''}
        </section>""")
    html = f"""<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Tugas Portofolio · Riovaldo Arion Darendra</title>
<link rel="stylesheet" href="slides.css?v=signal5">
<script src="slides.js?v=signal6" defer></script>
</head>
<body>
<canvas id="matrix" aria-hidden="true"></canvas>
<div class="terminal-field" aria-hidden="true"><pre></pre></div>
<audio id="music" src="../assets/leberch-cyberpunk-437545.mp3" loop preload="none"></audio>
<div class="shell">
  <header class="bar">

    <div class="tools">
      <a class="download" href="portofolio-riovaldo.pptx" download title="Unduh PowerPoint" aria-label="Unduh PowerPoint">↓</a>
    </div>
  </header>
  <main id="deck" aria-label="Presentasi tugas portofolio">{''.join(deck)}
  </main>
  <nav id="navigation" class="bar" aria-label="Navigasi slide" hidden>
    <button id="previous" type="button">←</button>
    <div class="position">

      <select id="slide-picker" aria-label="Pilih slide">{''.join(options)}</select>
    </div>
    <button id="next" type="button">→</button>
    <progress id="progress" aria-label="Posisi slide" max="{len(records)}" value="1"></progress>
  </nav>
</div>
</body>
</html>
"""
    (OUT / "index.html").write_text("\n".join(line.rstrip() for line in html.splitlines()) + "\n", encoding="utf-8")

def text(slide, value, x, y, width, height, size, color, *, bold=False):
    shape = slide.shapes.add_textbox(*(Inches(n) for n in (x, y, width, height)))
    shape.text_frame.word_wrap = True
    paragraph = shape.text_frame.paragraphs[0]
    run = paragraph.add_run()
    run.text = value
    run.font.name = "Arial"
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = RGBColor.from_string(color)
    return run

PREVIEW_SECONDS = {
    "precision-shooter.mp4": "12",
    "parkour-shooter.mp4": "12",
    "semester-terakhir.mp4": "25",
}

def build_pptx(records):
    presentation = Presentation()
    presentation.slide_width = Inches(13.333)
    presentation.slide_height = Inches(7.5)
    presentation.core_properties.title = "Portofolio Game Developer"
    presentation.core_properties.author = "Riovaldo Arion Darendra"
    posters = OUT / "posters"
    posters.mkdir(exist_ok=True)
    with TemporaryDirectory() as temporary:
        for number, (label, title, paragraphs, media, link) in enumerate(records, 1):
            slide = presentation.slides.add_slide(presentation.slide_layouts[6])
            slide.background.fill.solid()
            slide.background.fill.fore_color.rgb = RGBColor.from_string("200E16")
            text(slide, label.upper(), .6, .45, 8, .35, 13, "FF6170", bold=True)
            if title == "Terima Kasih":
                text(slide, title, 1.6, 2.65, 10.5, 1.5, 72, "F3F9F5", bold=True)
            else:
                text(slide, title, .6, 1.05, 12, 1, 38, "F3F9F5", bold=True)
            if media:
                text(slide, paragraphs[0], .6, 2.24, 4.25, .8, 17, "FF6170")
                text(slide, paragraphs[1], .6, 3.17, 4.25, 2.5, 22, "F3F9F5")
                poster = Path(temporary) / "preview.jpg"
                source = ROOT / media_path(media)
                seek = [] if media.endswith(".png") else ["-ss", PREVIEW_SECONDS.get(media, "1")]
                run(["ffmpeg", "-loglevel", "error", "-y", *seek, "-i", str(source),
                     "-frames:v", "1", "-vf",
                     "scale=960:540:force_original_aspect_ratio=decrease,pad=960:540:(ow-iw)/2:(oh-ih)/2,setsar=1",
                     str(poster)], check=True)
                if not media.endswith(".png"):
                    run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(poster),
                         "-vf", "scale=800:-1", "-quality", "75",
                         str(posters / f"{Path(media).stem}.webp")], check=True)
                image = slide.shapes.add_picture(str(poster), Inches(5.18), Inches(2.22), width=Inches(7.55))
                destination = link if media.endswith(".png") else f"{SITE}tugas-porto/#slide-{number}"
                image.line.color.rgb = RGBColor.from_string("FF4057")
                image.line.width = Pt(2)
                if title == "Bot-Vera":
                    text(slide, "Mainkan di itch.io", .6, 6.08, 4.2, .48, 16, "7BEAF1").hyperlink.address = link
                image.click_action.hyperlink.address = destination
                text(slide, "Klik gambar untuk membuka " + ("halaman proyek" if media.endswith(".png") else "demo"),
                     5.12, 6.5, 7.55, .35, 13, "FF6170").hyperlink.address = destination
            elif number == 1:
                for index, line in enumerate(paragraphs):
                    text(slide, line, .6, 2.22 + index * 1.1, 7.8, 1.05, 22, "F3F9F5")
                slide.shapes.add_picture(str(ROOT / "assets/gifs/Discord_zO2DCow5np.gif"),
                                         Inches(9.3), Inches(2.2), height=Inches(3.55))
            else:
                for index, line in enumerate(paragraphs):
                    text(slide, line, .6, 2.22 + index * 1.1, 11.7, 1.05, 22, "F3F9F5")
            text(slide, SITE, .6, 6.96, 8, .34, 12, "FF6170").hyperlink.address = SITE
            text(slide, f"{number:02} / {len(records):02}", 11.48, 6.96, 1.1, .34, 12, "FF6170")
    presentation.save(OUT / "portofolio-riovaldo.pptx")

if __name__ == "__main__":
    records = list(slides())
    build_web(records)
    build_pptx(records)
