# jfet-analyzer

Lab 05 — โปรเจกต์ใหม่คนละ repo จาก BJT Simulator.
วิเคราะห์ **N-channel JFET self-bias** ด้วยแบบจำลอง Shockley แบบ CLI (ไม่มี Flask / ngspice / GUI).

**หัวข้อแรกของฉัน (`VDD = 16 V`):** หา `IDQ, VGSQ, VDSQ` + พล็อตเส้น JFET/เส้นโหลด/Q-Point + ตรวจเงื่อนไข `VP <= VGS <= 0`.
รายละเอียดอยู่ใน [`docs/ideas.md`](docs/ideas.md) (แยก `Before AI` ของฉันออกจาก `AI Review` ชัดเจน).

## สถานะตอนนี้

- [x] Step 0 — สร้าง repo ใหม่บน GitHub และ clone มาทำงาน (คนละ repo จาก `BJT-DC-Bias-Web-App`)
- [x] Step 1–2 — คิดโจทย์เองจาก `Scobe งาน.pdf` + รับ AI review แบบถามทีละข้อ (คุณเลือกเอง 2 ข้อ) → `docs/ideas.md`
- [~] Step 3–4 — ร่าง `docs/design.md` แล้ว (FR/NFR/AC/Contract/Diagram ครบ) **รอคุณเติม `Design reviewed and approved by me` เองก่อน Step 5**
- [ ] Step 5–6 — `src/jfet_model.py`, `src/self_bias.py`, CLI, `outputs/transfer_curve.png`
- [ ] Step 7 — `docs/validation.md` (J1, J3, J4, J-my, J5)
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

## คำสั่งรัน

ยังไม่มีโค้ด — จะเพิ่มใน README นี้ตอน Step 5–6 พร้อมตัวอย่าง output จริง

## สภาพแวดล้อมที่ทดสอบ (จะอัปเดตตอนรันจริง)

- Python 3.14.2 (`py --version` บนเครื่องนี้)
- Windows (Git Bash / PowerShell)
- dependency ที่จะใช้: Python standard library + `matplotlib` (สำหรับกราฟ) เท่านั้น

## Repo

https://github.com/khemchira1562-dotcom/jfet-analyzer
