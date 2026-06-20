#!/usr/bin/env python3
"""Generate a photo-based knee exercise plan PDF for an older adult.

The document is intentionally conservative: it gives general exercise
guidance, safety rules, and red flags while avoiding diagnosis.
"""

from __future__ import annotations

import json
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path

from PIL import Image as PILImage
from PIL import ImageDraw, ImageFont, ImageSequence
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image,
    KeepTogether,
    ListFlowable,
    ListItem,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[1]
ASSET_DIR = ROOT / "assets" / "knee_exercise_plan"
OUTPUT = ROOT / "deliverables" / "knee_exercise_plan_for_66_year_old.pdf"


@dataclass(frozen=True)
class Media:
    key: str
    filename: str
    title: str


@dataclass(frozen=True)
class Exercise:
    title: str
    why: str
    photo_key: str | None
    steps: tuple[str, ...]
    dose: str
    notes: str


MEDIA = (
    Media(
        "knee_extension",
        "Knee_extension-CDC_strength_training_for_older_adults.gif",
        "Seated knee extension",
    ),
    Media(
        "knee_curl",
        "Knee_curl-CDC_strength_training_for_older_adults.gif",
        "Standing knee curl",
    ),
    Media(
        "hip_abduction",
        "Hip_abduction-CDC_strength_training_for_older_adults.gif",
        "Standing side leg raise",
    ),
    Media("squat", "Squat-CDC_strength_training_for_older_adults.gif", "Supported mini squat"),
    Media("step_up", "Step_up-CDC_strength_training_for_older_adults.gif", "Low step-up"),
    Media("toe_stand", "Toe_stand-CDC_strength_training_for_older_adults.gif", "Toe/calf raise"),
    Media(
        "hamstring_stretch",
        "Hamstring_stretch-CDC_strength_training_for_older_adults.gif",
        "Hamstring stretch",
    ),
    Media("quad_stretch", "Quad_stretch-CDC_strength_training_for_older_adults.gif", "Quadriceps stretch"),
)


EXERCISES = (
    Exercise(
        "1. Morning knee range-of-motion warm-up",
        "Reduces stiffness before standing, stairs, or walking.",
        None,
        (
            "Sit or lie comfortably. Do 20 ankle pumps on each side.",
            "Slide one heel toward the body as far as comfortable, then slide it straight again.",
            "Keep the movement slow and smooth; do not force the knee.",
        ),
        "1-2 sets of 10 gentle bends per knee, every morning.",
        "Use heat for 10 minutes first if mornings are very stiff.",
    ),
    Exercise(
        "2. Quad set / knee press",
        "Turns on the thigh muscle that protects and controls the knee.",
        None,
        (
            "Lie or sit with the leg straight and toes pointing up.",
            "Tighten the front thigh muscle and gently press the back of the knee down.",
            "Hold, then fully relax before the next repetition.",
        ),
        "10 repetitions per knee, 5-second holds, daily.",
        "This is the easiest strengthening option on painful days.",
    ),
    Exercise(
        "3. Seated knee extension",
        "Strengthens the quadriceps for standing, walking, and stairs.",
        "knee_extension",
        (
            "Sit tall in a sturdy chair with the back supported.",
            "Slowly straighten one knee until the leg is nearly straight.",
            "Pause briefly, then lower slowly with control.",
        ),
        "2 sets of 8-12 per side, 3 days per week.",
        "Start without ankle weights. Add light resistance only when pain-free.",
    ),
    Exercise(
        "4. Straight leg raise",
        "Builds thigh strength without repeated knee bending.",
        None,
        (
            "Lie on the back with one knee bent and the exercising leg straight.",
            "Tighten the thigh of the straight leg and lift it 6-8 inches.",
            "Hold 2-3 seconds, then lower slowly.",
        ),
        "1-2 sets of 8-10 per side, 3 days per week.",
        "Skip this if it causes back pain or sharp knee pain; use quad sets instead.",
    ),
    Exercise(
        "5. Standing knee curl",
        "Strengthens the hamstrings, which help control the knee.",
        "knee_curl",
        (
            "Stand holding a counter or sturdy chair.",
            "Bend one knee and bring the heel gently toward the buttock.",
            "Pause, then lower the foot slowly.",
        ),
        "2 sets of 8-12 per side, 3 days per week.",
        "Keep hips level; avoid arching the back.",
    ),
    Exercise(
        "6. Standing side leg raise",
        "Strengthens hip muscles that help keep the knee aligned.",
        "hip_abduction",
        (
            "Stand tall holding a chair or counter.",
            "Keep toes pointing forward and lift one leg out to the side.",
            "Pause briefly, then lower slowly.",
        ),
        "2 sets of 8-12 per side, 3 days per week.",
        "Small movement is enough; do not lean the trunk.",
    ),
    Exercise(
        "7. Sit-to-stand from a chair",
        "Builds practical strength for daily life while training safe knee alignment.",
        None,
        (
            "Sit near the front of a sturdy chair with feet hip-width apart.",
            "Lean slightly forward and stand up, using hands if needed.",
            "Sit back down slowly and quietly.",
        ),
        "1-2 sets of 5-10, 3 days per week.",
        "Keep knees pointing over the second toe; raise the seat height if painful.",
    ),
    Exercise(
        "8. Supported mini squat",
        "Strengthens thighs and hips if the knee tolerates bending.",
        "squat",
        (
            "Stand holding a counter or chair with feet hip-width apart.",
            "Bend knees only a little, as if beginning to sit.",
            "Return to standing by pressing through the whole foot.",
        ),
        "1-2 sets of 6-10, 2-3 days per week.",
        "Do not go deep. Stop if pain rises or swelling appears later.",
    ),
    Exercise(
        "9. Toe/calf raise",
        "Strengthens calves and ankles for balance and walking.",
        "toe_stand",
        (
            "Stand behind a sturdy chair, fingers resting lightly for balance.",
            "Rise onto the balls of the feet.",
            "Pause, then lower slowly.",
        ),
        "2 sets of 8-12, 3 days per week.",
        "Keep body upright; do not bounce.",
    ),
    Exercise(
        "10. Low step-up",
        "Progression for stair confidence once pain and swelling are controlled.",
        "step_up",
        (
            "Use a low step and hold a rail or counter.",
            "Step up slowly, straighten the leg, then step back down with control.",
            "Alternate sides or complete one side before switching.",
        ),
        "1 set of 6-8 per side, 2 days per week.",
        "Start with a very low step. Skip during flare-ups.",
    ),
    Exercise(
        "11. Hamstring stretch",
        "Improves back-of-thigh flexibility, which can reduce knee strain.",
        "hamstring_stretch",
        (
            "Sit near the edge of a chair with one leg straight and heel on the floor.",
            "Keep the back long and hinge forward from the hips.",
            "Stop when a gentle stretch is felt behind the thigh.",
        ),
        "2 holds of 20-30 seconds per side, most days.",
        "Stretch should feel mild, not sharp or electric.",
    ),
    Exercise(
        "12. Gentle quadriceps stretch",
        "Targets the front thigh if tolerated.",
        "quad_stretch",
        (
            "Stand near a stable support or lie on the side.",
            "Bend the knee only as far as comfortable.",
            "Hold a gentle front-thigh stretch, then release slowly.",
        ),
        "1-2 holds of 15-20 seconds per side, most days.",
        "Avoid this stretch if it pinches the knee; use heel slides instead.",
    ),
)


def download_media() -> dict[str, Path]:
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    rendered: dict[str, Path] = {}
    for media in MEDIA:
        original_path = ASSET_DIR / media.filename
        if not original_path.exists():
            url = resolve_commons_file_url(media.filename)
            request = urllib.request.Request(
                url,
                headers={
                    "User-Agent": "Mozilla/5.0 knee-exercise-plan-generator/1.0",
                    "Referer": "https://commons.wikimedia.org/",
                },
            )
            with urllib.request.urlopen(request, timeout=30) as response:
                original_path.write_bytes(response.read())
        rendered[media.key] = make_contact_sheet(original_path, media)
    return rendered


def resolve_commons_file_url(filename: str) -> str:
    api_url = (
        "https://commons.wikimedia.org/w/api.php?action=query"
        f"&titles={urllib.parse.quote('File:' + filename)}"
        "&prop=imageinfo&iiprop=url&format=json"
    )
    request = urllib.request.Request(
        api_url,
        headers={"User-Agent": "Mozilla/5.0 knee-exercise-plan-generator/1.0"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        data = json.load(response)

    page = next(iter(data["query"]["pages"].values()))
    try:
        return page["imageinfo"][0]["url"]
    except (KeyError, IndexError) as exc:
        raise RuntimeError(f"Could not resolve Wikimedia Commons file: {filename}") from exc


def make_contact_sheet(source: Path, media: Media) -> Path:
    target = ASSET_DIR / f"{media.key}.png"
    if target.exists():
        return target

    with PILImage.open(source) as image:
        frames = [frame.convert("RGBA") for frame in ImageSequence.Iterator(image)]

    if not frames:
        raise RuntimeError(f"No frames found in {source}")

    selected = [frames[0]]
    if len(frames) > 1:
        selected.append(frames[-1])

    tile_w, tile_h = 360, 360
    label_h = 34
    margin = 16
    width = tile_w * len(selected) + margin * (len(selected) + 1)
    height = tile_h + label_h + margin * 2
    sheet = PILImage.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 19)
    except OSError:
        font = ImageFont.load_default()

    labels = ("Start", "Finish") if len(selected) == 2 else ("Photo",)
    for index, frame in enumerate(selected):
        frame = frame.convert("RGB")
        frame.thumbnail((tile_w, tile_h), PILImage.Resampling.LANCZOS)
        x = margin + index * (tile_w + margin) + (tile_w - frame.width) // 2
        y = margin + label_h + (tile_h - frame.height) // 2
        draw.text((margin + index * (tile_w + margin), margin), labels[index], fill="#2b3a42", font=font)
        sheet.paste(frame, (x, y))

    draw.rectangle((0, 0, width - 1, height - 1), outline="#d0d7de", width=2)
    sheet.save(target)
    return target


def paragraph(text: str, style: ParagraphStyle) -> Paragraph:
    return Paragraph(text, style)


def bullets(items: tuple[str, ...] | list[str], style: ParagraphStyle) -> ListFlowable:
    return ListFlowable(
        [ListItem(Paragraph(item, style), leftIndent=12) for item in items],
        bulletType="bullet",
        leftIndent=16,
    )


def build_styles():
    styles = getSampleStyleSheet()
    styles["Title"].fontName = "Helvetica-Bold"
    styles["Title"].fontSize = 24
    styles["Title"].leading = 29
    styles["Title"].textColor = colors.HexColor("#1f4e5f")
    styles["Heading1"].fontName = "Helvetica-Bold"
    styles["Heading1"].fontSize = 16
    styles["Heading1"].leading = 20
    styles["Heading1"].spaceBefore = 14
    styles["Heading1"].spaceAfter = 8
    styles["Heading1"].textColor = colors.HexColor("#1f4e5f")
    styles["Heading2"].fontName = "Helvetica-Bold"
    styles["Heading2"].fontSize = 12
    styles["Heading2"].leading = 15
    styles["Heading2"].spaceBefore = 7
    styles["Heading2"].spaceAfter = 4
    styles["BodyText"].fontName = "Helvetica"
    styles["BodyText"].fontSize = 9.5
    styles["BodyText"].leading = 13
    styles["BodyText"].spaceAfter = 5
    styles.add(
        ParagraphStyle(
            name="Small",
            parent=styles["BodyText"],
            fontSize=8,
            leading=10,
            textColor=colors.HexColor("#4d5963"),
        )
    )
    styles.add(
        ParagraphStyle(
            name="CenterSmall",
            parent=styles["Small"],
            alignment=TA_CENTER,
        )
    )
    styles.add(
        ParagraphStyle(
            name="Callout",
            parent=styles["BodyText"],
            backColor=colors.HexColor("#fff8dc"),
            borderColor=colors.HexColor("#e7c873"),
            borderPadding=7,
            borderWidth=0.8,
            leading=13,
        )
    )
    styles.add(
        ParagraphStyle(
            name="Danger",
            parent=styles["BodyText"],
            backColor=colors.HexColor("#fdecea"),
            borderColor=colors.HexColor("#d93025"),
            borderPadding=7,
            borderWidth=0.8,
            leading=13,
        )
    )
    styles.add(
        ParagraphStyle(
            name="Footer",
            parent=styles["Small"],
            alignment=TA_CENTER,
        )
    )
    return styles


def table_style(header: bool = True) -> TableStyle:
    commands = [
        ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#d0d7de")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]
    if header:
        commands.extend(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f4e5f")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ]
        )
    return TableStyle(commands)


def add_page_number(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#667085"))
    canvas.drawCentredString(letter[0] / 2, 0.35 * inch, f"Page {doc.page}")
    canvas.restoreState()


def exercise_card(exercise: Exercise, image_paths: dict[str, Path], styles) -> KeepTogether:
    content = [
        Paragraph(exercise.title, styles["Heading2"]),
        Paragraph(f"<b>Purpose:</b> {exercise.why}", styles["BodyText"]),
    ]
    if exercise.photo_key:
        img_path = image_paths[exercise.photo_key]
        img = Image(str(img_path))
        max_w, max_h = 4.8 * inch, 2.0 * inch
        scale = min(max_w / img.imageWidth, max_h / img.imageHeight)
        img.drawWidth = img.imageWidth * scale
        img.drawHeight = img.imageHeight * scale
        content.append(img)
        content.append(Paragraph("Photo panels: CDC / Wikimedia Commons, public domain.", styles["Small"]))
    content.extend(
        [
            bullets(list(exercise.steps), styles["BodyText"]),
            Paragraph(f"<b>Dose:</b> {exercise.dose}", styles["BodyText"]),
            Paragraph(f"<b>Form note:</b> {exercise.notes}", styles["BodyText"]),
        ]
    )
    table = Table([[content]], colWidths=[6.7 * inch])
    table.setStyle(
        TableStyle(
            [
                ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#d0d7de")),
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#fbfcfd")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    return KeepTogether([table, Spacer(1, 0.12 * inch)])


def two_column_cards(exercises, image_paths, styles):
    rows = []
    for i in range(0, len(exercises), 2):
        left = exercise_card(exercises[i], image_paths, styles)
        right = exercise_card(exercises[i + 1], image_paths, styles) if i + 1 < len(exercises) else ""
        rows.append([left, right])
    table = Table(rows, colWidths=[3.35 * inch, 3.35 * inch], hAlign="LEFT")
    table.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
    return table


def add_exercise_cards(story, exercises, image_paths, styles) -> None:
    for exercise in exercises:
        story.append(exercise_card(exercise, image_paths, styles))


def build_pdf() -> None:
    image_paths = download_media()
    styles = build_styles()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    doc = SimpleDocTemplate(
        str(OUTPUT),
        pagesize=letter,
        rightMargin=0.55 * inch,
        leftMargin=0.55 * inch,
        topMargin=0.55 * inch,
        bottomMargin=0.55 * inch,
        title="Comprehensive Knee Exercise Plan",
        author="Generated educational plan with CDC/NHS references",
    )
    story = []

    story.append(Paragraph("Comprehensive Knee Exercise Plan", styles["Title"]))
    story.append(Paragraph("For a 66-year-old with knee stiffness and pain", styles["Heading2"]))
    story.append(
        Paragraph(
            "This general plan is meant to support safer movement, reduce morning stiffness, "
            "and build strength around the knees. It is not a diagnosis and should not replace "
            "care from a physician or physical therapist, especially because symptoms are worse "
            "on one side.",
            styles["Callout"],
        )
    )
    story.append(Spacer(1, 0.1 * inch))

    red_flags = [
        "new major swelling, warmth, redness, fever, or feeling ill",
        "knee locks, gives way repeatedly, or he cannot bear weight",
        "pain after a fall, twist, or accident",
        "calf swelling/pain, shortness of breath, chest pain, or sudden weakness",
        "morning stiffness lasting longer than 30-60 minutes or several swollen joints",
        "pain that keeps worsening despite reducing activity",
    ]
    story.append(Paragraph("<b>Get medical advice urgently or promptly if any of these apply:</b>", styles["Danger"]))
    story.append(bullets(red_flags, styles["BodyText"]))

    story.append(Paragraph("How hard should it feel?", styles["Heading1"]))
    rules = [
        [
            Paragraph("<b>Green light</b>", styles["BodyText"]),
            Paragraph("0-3/10 discomfort that eases after warm-up and settles by the next day.", styles["BodyText"]),
        ],
        [
            Paragraph("<b>Yellow light</b>", styles["BodyText"]),
            Paragraph("4-5/10 discomfort, limping, or soreness lasting into the next day: reduce range, repetitions, or exercise choice.", styles["BodyText"]),
        ],
        [
            Paragraph("<b>Red light</b>", styles["BodyText"]),
            Paragraph("sharp pain, catching/locking, new swelling, heat, or pain above 5/10: stop and seek clinical advice.", styles["BodyText"]),
        ],
    ]
    pain_table = Table(rules, colWidths=[1.35 * inch, 5.25 * inch])
    pain_table.setStyle(table_style(header=False))
    story.append(pain_table)

    story.append(Paragraph("Weekly structure", styles["Heading1"]))
    weekly = [
        [
            Paragraph("<b>Part</b>", styles["BodyText"]),
            Paragraph("<b>Frequency</b>", styles["BodyText"]),
            Paragraph("<b>What to do</b>", styles["BodyText"]),
        ],
        [
            Paragraph("Morning stiffness routine", styles["BodyText"]),
            Paragraph("Daily", styles["BodyText"]),
            Paragraph("Heat if helpful, ankle pumps, heel slides, quad sets, short easy walk indoors.", styles["BodyText"]),
        ],
        [
            Paragraph("Strength routine", styles["BodyText"]),
            Paragraph("3 non-consecutive days/week", styles["BodyText"]),
            Paragraph("Choose 5-7 exercises from the plan. Start with 1 set; build to 2 sets.", styles["BodyText"]),
        ],
        [
            Paragraph("Low-impact cardio", styles["BodyText"]),
            Paragraph("Most days as tolerated", styles["BodyText"]),
            Paragraph("Walking, stationary cycling, swimming, or water walking. Start 5-10 minutes; build gradually.", styles["BodyText"]),
        ],
        [
            Paragraph("Stretching", styles["BodyText"]),
            Paragraph("Most days", styles["BodyText"]),
            Paragraph("Gentle hamstring/calf/quadriceps stretches after warming up.", styles["BodyText"]),
        ],
        [
            Paragraph("Recovery", styles["BodyText"]),
            Paragraph("As needed", styles["BodyText"]),
            Paragraph("Use shorter walks, fewer reps, or only mobility work during flare-ups. Ice 10-15 minutes if swollen.", styles["BodyText"]),
        ],
    ]
    weekly_table = Table(weekly, colWidths=[1.45 * inch, 1.45 * inch, 3.9 * inch])
    weekly_table.setStyle(table_style())
    story.append(weekly_table)

    story.append(Paragraph("Suggested first 2 weeks", styles["Heading1"]))
    starter = [
        "Morning: ankle pumps + heel slides + quad sets before longer standing.",
        "Strength days: seated knee extension, straight leg raise or quad set, standing knee curl, side leg raise, toe/calf raise, sit-to-stand.",
        "Cardio: comfortable walking or cycling in short bouts; total time matters more than doing it all at once.",
        "Avoid deep squats, kneeling, running, jumping, or long stair sessions while symptoms are active.",
    ]
    story.append(bullets(starter, styles["BodyText"]))

    story.append(PageBreak())
    story.append(Paragraph("Exercise instructions with photo panels", styles["Heading1"]))
    story.append(
        Paragraph(
            "Use a sturdy chair, counter, or rail. Move slowly enough that he can control the knee "
            "and keep the kneecap pointing in the same direction as the toes.",
            styles["BodyText"],
        )
    )
    add_exercise_cards(story, EXERCISES[:6], image_paths, styles)
    story.append(PageBreak())
    story.append(Paragraph("Exercise instructions with photo panels continued", styles["Heading1"]))
    add_exercise_cards(story, EXERCISES[6:], image_paths, styles)

    story.append(PageBreak())
    story.append(Paragraph("Progression plan", styles["Heading1"]))
    progression = [
        [
            Paragraph("<b>Stage</b>", styles["BodyText"]),
            Paragraph("<b>Goal</b>", styles["BodyText"]),
            Paragraph("<b>Progress when...</b>", styles["BodyText"]),
        ],
        [
            Paragraph("Stage 1: calm and mobile", styles["BodyText"]),
            Paragraph("Daily motion; 1 set of easy strength exercises.", styles["BodyText"]),
            Paragraph("Pain stays 0-3/10 and no extra swelling the next morning.", styles["BodyText"]),
        ],
        [
            Paragraph("Stage 2: build capacity", styles["BodyText"]),
            Paragraph("2 sets for most exercises; longer walks/cycling in small increases.", styles["BodyText"]),
            Paragraph("Exercises feel moderate, controlled, and he is not limping afterward.", styles["BodyText"]),
        ],
        [
            Paragraph("Stage 3: function", styles["BodyText"]),
            Paragraph("Add low step-ups, slightly lower chair for sit-to-stand, or light ankle resistance.", styles["BodyText"]),
            Paragraph("Stairs and walking are improving and symptoms are predictable.", styles["BodyText"]),
        ],
    ]
    progression_table = Table(progression, colWidths=[1.55 * inch, 2.55 * inch, 2.65 * inch])
    progression_table.setStyle(table_style())
    story.append(progression_table)

    story.append(Paragraph("Flare-up adjustment", styles["Heading1"]))
    story.append(
        Paragraph(
            "If the knee becomes more painful or swollen, reduce to the morning mobility routine, "
            "quad sets, and short easy walking for 24-48 hours. Restart strengthening at about half "
            "the previous repetitions once symptoms settle.",
            styles["BodyText"],
        )
    )

    story.append(Paragraph("Simple weekly tracker", styles["Heading1"]))
    tracker_rows = [
        [
            Paragraph("<b>Week</b>", styles["BodyText"]),
            Paragraph("<b>Morning stiffness minutes</b>", styles["BodyText"]),
            Paragraph("<b>Worst pain 0-10</b>", styles["BodyText"]),
            Paragraph("<b>Strength sessions</b>", styles["BodyText"]),
            Paragraph("<b>Walking/cycling minutes</b>", styles["BodyText"]),
            Paragraph("<b>Notes/swelling</b>", styles["BodyText"]),
        ]
    ]
    for week in range(1, 7):
        tracker_rows.append([str(week), "", "", "", "", ""])
    tracker = Table(tracker_rows, colWidths=[0.45 * inch, 1.2 * inch, 0.8 * inch, 0.9 * inch, 1.15 * inch, 2.15 * inch])
    tracker.setStyle(table_style())
    story.append(tracker)

    story.append(Paragraph("Practical tips", styles["Heading1"]))
    tips = [
        "Supportive shoes and a walking stick in the opposite hand can reduce load on the painful knee.",
        "Break walking into shorter sessions if one longer walk causes next-day stiffness.",
        "For stairs: step up with the stronger leg first; step down with the more painful leg first, using a rail.",
        "Weight management, sleep, and regular low-impact activity can meaningfully affect knee symptoms.",
        "A physical therapist can personalize exercise selection, check gait, and assess whether one-sided symptoms need specific treatment.",
    ]
    story.append(bullets(tips, styles["BodyText"]))

    story.append(Paragraph("Sources and image credits", styles["Heading1"]))
    source_text = [
        "Exercise guidance cross-checked against NHS Inform knee osteoarthritis exercises; University Hospital Southampton NHS knee strengthening exercises; and CDC/Tufts Growing Stronger: Strength Training for Older Adults.",
        "Photo panels are derived from CDC strength-training media hosted on Wikimedia Commons. The files are public domain because they are works of the U.S. Centers for Disease Control and Prevention.",
        "This PDF is educational and should be reviewed with a clinician if there is significant pain, swelling, medical complexity, recent surgery, or uncertainty about diagnosis.",
    ]
    story.append(bullets(source_text, styles["Small"]))

    doc.build(story, onFirstPage=add_page_number, onLaterPages=add_page_number)


if __name__ == "__main__":
    build_pdf()
    print(f"Created {OUTPUT}")
