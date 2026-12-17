# validation.md — ตรวจผลจริง Lab 05

รันบน Windows ด้วย `py` (Python 3.14.2) + `matplotlib 3.11.2`
หลักฐานดิบ: [`docs/evidence/step7_runs.txt`](evidence/step7_runs.txt) (คัดลอกจากผลรันจริง ไม่ได้แต่งตัวเลข)

---

## 1. ตาราง Acceptance Cases

| Case | Input | Expected | Observed (จากการรันจริง) | PASS/FAIL | หมายเหตุ |
|---|---|---|---|---|---|
| **J1** | `IDSS=8 mA, VP=−4 V, VGS=0 V` | `ID=8.00 mA`, `valid` | `ID=8.0000 mA`, `status=valid` | **PASS** | จุดตั้งต้นเส้น Shockley |
| **J2** | `IDSS=8, VP=−4, VGS=−4 V` | `ID≈0`, `cutoff` | `ID=0.0000 mA`, `status=cutoff` | **PASS** | `VGS <= VP` → ตัดแล้ว ไม่ใช้กำลังสอง |
| **J3** | `IDSS=8, VP=−4, VGS=−2 V` | `ID=8(1−(−2/−4))²=2.00 mA` | `ID=2.0000 mA`, `status=valid` | **PASS** | แทนค่าสมการด้วยมือด้านล่าง |
| **J4** | `VDD=15 V, RD=2 kΩ, RS=1 kΩ, IDSS=8 mA, VP=−4 V` | `IDQ=2 mA, VGSQ=−2 V, VDSQ=9 V`, `saturation-valid` | `IDQ=2.0000 mA, VGSQ=−2.0000 V, VDSQ=9.0000 V`, `status=saturation-valid` | **PASS** | ฐานที่อาจารย์กำหนด |
| **J5** | เหมือน J4 แต่ `VDD=6 V` | `VDS=0 < VGS−VP=2` → `Warning / Model not applicable`, **ไม่ฟันธง Q-point** | `VDSQ=0.0000 V`, `status=model-not-applicable`, `WARNING: VDS 0.00 V < VGS-VP 2.00 V`, `Do NOT report this as a reliable Q-point.` | **PASS** | ตรวจ region สำคัญที่สุด |
| **J-my** | เหมือน J4 แต่ `VDD=16 V` | `IDQ=2 mA, VGSQ=−2 V, VDSQ=10 V`, `saturation-valid` | `IDQ=2.0000 mA, VGSQ=−2.0000 V, VDSQ=10.0000 V`, `status=saturation-valid` | **PASS** | โจทย์หัวข้อแรกของคุณ |
| **J6** | `IDSS=8, VP=−4, VGS=+0.5 V` | `invalid`, **ห้ามใช้สมการกำลังสองต่อ** | `ID=0.0000 mA`, `status=invalid`, `Shockley quadratic was NOT applied.` | **PASS** | Model limit ตามใบงาน |
| **Extra** | `IDSS=6 mA, VP=−4, VGS=−2 V` | เปลี่ยน input แล้วผลต้องเปลี่ยนจาก `2.00 → 1.50 mA` | `ID=1.5000 mA`, `status=valid` | **PASS** | ตรวจตามบรรทัด 263 ของอาจารย์ |

> รวม **8 cases** (อาจารย์ขอ ≥4 และต้องมี Transfer / Self-Bias ปกติ / กรณี Warning — ครบ)

---

## 2. แทนค่าสมการด้วยมือ (ตามที่อาจารย์บังคับ อย่างน้อย 1 Transfer + 1 Self-Bias)

### 2.1 Transfer — J3

\[
I_D = I_{DSS}\left(1-\frac{V_{GS}}{V_P}\right)^2
= 8\left(1-\frac{-2}{-4}\right)^2
= 8(1-0.5)^2 = 8 \times 0.25 = 2.00\ \text{mA}
\]

ตรงกับ Observed `2.0000 mA` ✅

### 2.2 Self-Bias — J4

สมการร่วม: `VGS = −ID·RS = −ID·1` และ `VP = −4`

\[
I_D = 8\left(1+\frac{I_D R_S}{V_P}\right)^2
= 8\left(1-\frac{I_D}{4}\right)^2
= 8 - 4I_D + 0.5I_D^2
\]

\[
0.5I_D^2 - 5I_D + 8 = 0 \;\Rightarrow\; I_D = 2.00 \text{ หรือ } 8.00\ \text{mA}
\]

**การเลือก physical root:**

| ราก | `VGS = −ID·1` | อยู่ใน `VP <= VGS <= 0` หรือไม่ | ตัดสิน |
|---:|---:|---|---|
| `2.00 mA` | `−2.00 V` | `−4 <= −2 <= 0` ✅ | **เลือก** |
| `8.00 mA` | `−8.00 V` | `−8 < −4` ❌ (`VDS = 15−8×3 = −8 V` ก็เป็นไปไม่ได้) | **ตัดทิ้ง** |

(ผลคูณของราก = `(VP/RS)² = 16 = 2×8` → รากที่เล็กกว่าเป็นรากในช่วงเสมอ)

จากนั้น:

\[
V_{GSQ} = -2.00 \times 1 = -2.00\ \text{V}
\]
\[
V_{DSQ} = 15 - 2.00(2+1) = 9.00\ \text{V}
\]
\[
V_{DS} = 9.00 \ge V_{GS}-V_P = -2-(-4) = 2.00\ \text{V} \; \checkmark
\]

สำหรับ **J-my** เปลี่ยนแค่ `VDD=16` → `VDSQ = 16−6 = 10.00 V` ✅  
สำหรับ **J5** เปลี่ยนแค่ `VDD=6` → `VDSQ = 0.00 < 2.00` → **Warning / Model not applicable** ⚠️

---

## 3. หลักฐานกราฟ

| ไฟล์ | สิ่งที่ควรเห็น | ขนาดไฟล์ |
|---|---|---:|
| `outputs/transfer_curve.png` | เส้น Shockley + เส้นโหลด `ID=−VGS/RS` + Q-Point ของ **J-my** (`−2 V, 2 mA`) | 75,323 bytes |
| `outputs/transfer_curve_j4.png` | เส้น Shockley + เส้นโหลด + Q-Point ของ **J4** | 75,323 bytes |
| `outputs/transfer_curve_warning.png` | มีเส้นโหลดแต่ **ไม่ mark Q-Point** เพราะโมเดลไม่ครอบคลุม (J5) | 71,118 bytes |

แกนตั้ง/แกนนอนถูกเซตในโค้ดเป็น `ID (mA)` และ `VGS (V)` และชุดข้อมูลมี 41 จุดตั้งแต่ `VP` ถึง `0 V`

> **Status การตรวจด้วยตา: PASS (ตรวจโดย Khemchira)** — นักศึกษาเปิด PNG ทั้ง 3 รูปแล้วยืนยันว่าถูกต้อง สมบูรณ์ โมเดล AI ใน session นี้ไม่รองรับ image input จึงไม่ได้เปิดดูเอง (ยังคงระบุไว้เพื่อความโปร่งใส)

- [x] `transfer_curve.png` เห็นแกนมีหน่วย `VGS (V)` / `ID (mA)`
- [x] เห็นเส้นโหลดตัดเส้น JFET ที่จุด `(-2 V, 2 mA)`
- [x] กราฟ J5 ไม่มี Q-Point ที่หลอกว่าใช้ได้

---

## 4. Checklist ก่อนส่ง Step 8

- [x] ตารางอย่างน้อย 4 cases พร้อม Expected / Observed / PASS–FAIL
- [x] แทนค่าสมการ Transfer 1 กรณี (J3)
- [x] แทนค่าสมการ Self-Bias 1 กรณี (J4) + อธิบาย physical root
- [x] กรณี Warning ตรวจแล้ว ไม่แสดงผลสำเร็จปลอม
- [x] เปิด PNG ตรวจด้วยตาโดย Khemchira → **PASS** (ถูกต้อง สมบูรณ์)
- [ ] เติมเหตุผล 4 ช่องใน `docs/ideas.md` + คำตอบ 5 ข้อ (ส่วนตัวของคุณ)
- [ ] Commit/Push รอบสุดท้าย + คัด SHA ส่ง Moodle

## 5. Recheck (ตรวจซ้ำ J1–J6 ตามสมการ/logic เดียวกับ src)

ตรวจซ้ำด้วยสูตร Shockley และสมการ self-bias (logic เดียวกับ `src/jfet_model.py` และ `src/self_bias.py`) บนเครื่อง local:

| Case | สมการ/อินพุต | ผลที่คำนวณได้ (Observed) | ผลเทียบสมการ | สรุป |
|---|---|---|---|---|
| J1 | IDSS=8, VP=-4, VGS=0 -> ID=IDSS(1-VGS/VP)^2 = 8(1-0)^2 | ID=8.0000 mA, status=valid | ID=8.0000 mA | PASS |
| J2 | IDSS=8, VP=-4, VGS=-4 (=VP) -> cutoff (VGS<=VP) | ID=0.0000 mA, status=cutoff | ID~0 (cutoff) | PASS |
| J3 | IDSS=8, VP=-4, VGS=-2 -> 8(1-(-2/-4))^2 = 8(0.5)^2 | ID=2.0000 mA, status=valid | ID=2.0000 mA | PASS |
| J4 | VDD=15,RD=2,RS=1,IDSS=8,VP=-4 -> roots จากสมการกำลังสอง | roots=2.0000,8.0000 mA; IDQ=2.0000 mA, VGSQ=-2.0000 V, VDSQ=9.0000 V, saturation-valid | IDQ=2,VGSQ=-2,VDSQ=9, saturation | PASS |
| J5 | เหมือน J4 แต่ VDD=6 | roots=2.0000,8.0000 mA; IDQ=2.0000 mA, VGSQ=-2.0000 V, VDSQ=0.0000 V, model-not-applicable; WARNING: VDS 0.00 V < VGS-VP 2.00 V: Warning / Model not applicable | VDS=0 < VGS-VP=2 -> Warning | PASS |
| J6 | IDSS=8, VP=-4, VGS=+0.5 (>0) -> นอกขอบเขตโมเดล | ID=0.0000 mA, status=invalid (ไม่ใช้สมการ Shockley ต่อ) | invalid / model limit | PASS |

สรุป J1–J6: ผลคำนวณตรงกับสมการทุกเคส (PASS ทั้งหมด) และ J5 ให้ Warning/Model not applicable ถูกต้อง (ไม่ฟันธง Q-point).
