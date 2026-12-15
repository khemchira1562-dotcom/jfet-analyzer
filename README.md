# jfet-analyzer

Lab 05 — โปรเจกต์ใหม่คนละ repo จาก BJT Simulator.
วิเคราะห์ **N-channel JFET self-bias** ด้วยแบบจำลอง Shockley แบบ CLI (ไม่มี Flask / ngspice / GUI).

**หัวข้อแรกของฉัน (`VDD = 16 V`):** หา `IDQ, VGSQ, VDSQ` + พล็อตเส้น JFET/เส้นโหลด/Q-Point + ตรวจเงื่อนไข `VP <= VGS <= 0`.
รายละเอียดอยู่ใน [`docs/ideas.md`](docs/ideas.md) (แยก `Before AI` ของฉันออกจาก `AI Review` ชัดเจน).

## สถานะตอนนี้

- [x] Step 0 — สร้าง repo ใหม่บน GitHub และ clone มาทำงาน (คนละ repo จาก `BJT-DC-Bias-Web-App`)
- [x] Step 1–2 — คิดโจทย์เองจาก `Scobe งาน.pdf` + รับ AI review แบบถามทีละข้อ (คุณเลือกเอง 2 ข้อ) → `docs/ideas.md`
- [x] Step 3–4 — `docs/design.md` ครบ FR/NFR/AC/Contract/Diagram และ approve โดย Khemchira แล้ว
- [x] Step 5 — `src/jfet_model.py` + `src/main.py` (transfer) + `outputs/transfer_curve.png` — รันจริงแล้ว
- [x] Step 6 — `src/self_bias.py` + Q-point / region / warning — รันจริงแล้ว (J4 / J-my / J5)
- [x] Step 7 — `docs/validation.md` (8 cases: J1/J2/J3/J4/J5/J-my/J6 + input-change) + หลักฐานดิบ `docs/evidence/step7_runs.txt` — ตรวจด้วยตาของ PNG ยังเป็น NOT RUN โดยคุณ
- [ ] Step 8 — push + ส่ง URL / commit SHA ใน Moodle

> โค้ด solver ยังไม่มีใน commit นี้ — commit นี้เป็น **แผน brainstorm** ก่อนลงมือเขียนโค้ดตามลำดับ Step ของใบงาน

## โครงสร้างที่วางไว้

```text
jfet-analyzer/
├─ README.md
├─ docs/
│  └─ ideas.md        # Before AI (ของฉัน) + AI Review + แผน
├─ src/               # จะเพิ่ม jfet_model.py / self_bias.py
└─ outputs/           # จะเพิ่ม transfer_curve.png
```

## ระบบหน่วยที่เลือก

ใช้ **`mA`, `kΩ`, `V`** ตลอด → `ID(mA) × R(kΩ) = V` (ไม่ต้องแปลง 10⁻³)
`VP` ต้อง `< 0`; ใช้ Shockley เฉพาะ `VP <= VGS <= 0`; `VGS < VP` = cutoff; `VGS > 0` = นอกสโคป (แจ้งเตือน)

## คำสั่งรัน (Step 5–6 — Transfer + Self-Bias)

รันจาก root ของ repo:

```powershell
py src/main.py transfer --idss 8 --vp -4 --vgs 0
py src/main.py transfer --idss 8 --vp -4 --vgs -2
py src/main.py transfer --idss 8 --vp -4 --vgs -4
py src/main.py transfer --idss 8 --vp -4 --vgs 0.5
py src/main.py transfer --idss 6 --vp -4 --vgs -2
py src/main.py curve --idss 8 --vp -4 --step 0.1 --out outputs/transfer_curve.png
```

### ผลที่รันได้จริง (Observed)

```text
IDSS=8 mA | VP=-4 V | VGS=0 V
ID=8.0000 mA | status=valid
note: Shockley applied inside VP <= VGS <= 0.

IDSS=8 mA | VP=-4 V | VGS=-2 V
ID=2.0000 mA | status=valid
note: Shockley applied inside VP <= VGS <= 0.

IDSS=8 mA | VP=-4 V | VGS=-4 V
ID=0.0000 mA | status=cutoff
note: VGS <= VP: JFET is at cutoff, ID is approximately 0 mA.

IDSS=8 mA | VP=-4 V | VGS=0.5 V
ID=0.0000 mA | status=invalid
note: VGS > 0 V is outside Lab 5 scope; Shockley quadratic was NOT applied.

IDSS=6 mA | VP=-4 V | VGS=-2 V
ID=1.5000 mA | status=valid
note: Shockley applied inside VP <= VGS <= 0.

points=41 | VGS -4..0 V
ID at VGS=0: 8.0000 mA
sample at VGS=-2 V: ID=2.0000 mA (valid)
saved: outputs\transfer_curve.png
```

การเปลี่ยน `IDSS` จาก `8 → 6 mA` ทำให้ `ID` ที่ `VGS=-2 V` เปลี่ยนจาก `2.0000 → 1.5000 mA` จริง (ตรวจตามที่อาจารย์ขอว่าปรับ input แล้วผลต้องเปลี่ยน)

กราฟ `outputs/transfer_curve.png` มีแกน `VGS (V)` และ `ID (mA)`, 41 จุดตั้งแต่ `VP` ถึง `0 V`, และ mark จุดตัวอย่าง `(-2 V, 2 mA)` — ใน Step 6 กราฟนี้ถูกเขียนทับโดยกราฟที่มีเส้นโหลด + Q-Point แล้ว (ดูด้านล่าง)

### Step 6 — Self-Bias Q-Point / Region / Warning

```powershell
py src/main.py bias --vdd 15 --rd 2 --rs 1 --idss 8 --vp -4 --out outputs/transfer_curve_j4.png
py src/main.py bias --vdd 16 --rd 2 --rs 1 --idss 8 --vp -4 --out outputs/transfer_curve.png
py src/main.py bias --vdd 6  --rd 2 --rs 1 --idss 8 --vp -4 --out outputs/transfer_curve_warning.png
```

ผลที่รันได้จริง:

```text
VDD=15 V | RD=2 kOhm | RS=1 kOhm | IDSS=8 mA | VP=-4 V
quadratic roots (mA): 2.0000, 8.0000
IDQ=2.0000 mA | VGSQ=-2.0000 V | VDSQ=9.0000 V
status=saturation-valid
note: VDS >= VGS-VP; saturation model applicable.

VDD=16 V | RD=2 kOhm | RS=1 kOhm | IDSS=8 mA | VP=-4 V
quadratic roots (mA): 2.0000, 8.0000
IDQ=2.0000 mA | VGSQ=-2.0000 V | VDSQ=10.0000 V
status=saturation-valid
note: VDS >= VGS-VP; saturation model applicable.

VDD=6 V | RD=2 kOhm | RS=1 kOhm | IDSS=8 mA | VP=-4 V
quadratic roots (mA): 2.0000, 8.0000
IDQ=2.0000 mA | VGSQ=-2.0000 V | VDSQ=0.0000 V
status=model-not-applicable
WARNING: VDS 0.00 V < VGS-VP 2.00 V: Warning / Model not applicable
Do NOT report this as a reliable Q-point.
```

- ราก `8.0000 mA` ถูก **ตัดทิ้ง** เพราะ `VGS = −8 V < VP = −4 V` (นอกช่วงฟิสิกส์)
- `VDD=15 V` = J4 ของอาจารย์ → `VDSQ=9 V`
- `VDD=16 V` = โจทย์หัวข้อแรกของคุณ (J-my) → `VDSQ=10 V`
- `VDD=6 V` = J5 → แจ้ง **Warning** แทนการอ้าง Q-point ที่เชื่อถือได้ ✅
- `outputs/transfer_curve.png` ตอนนี้มี **เส้น Shockley + เส้นโหลด `ID=−VGS/RS` + Q-Point** ตาม Step 2 Q1; กราฟ J4 และกรณี warning แยกไฟล์ไว้ใน `outputs/transfer_curve_j4.png` และ `outputs/transfer_curve_warning.png`

## สภาพแวดล้อมที่ทดสอบ (จะอัปเดตตอนรันจริง)

- Python 3.14.2 (`py --version` บนเครื่องนี้)
- Windows (Git Bash / PowerShell)
- dependency ที่จะใช้: Python standard library + `matplotlib` (สำหรับกราฟ) เท่านั้น

## Repo

https://github.com/khemchira1562-dotcom/jfet-analyzer
