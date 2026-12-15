# design.md — Requirements, Contract และ Architecture (Lab 05)

> **สถานะ: ร่างโดย AI ตามคำขอของคุณ (Step 3–4) — ยังไม่ approve**
> ต้องมีบรรทัด `Design reviewed and approved by me` ที่ **คุณเขียนเอง** ก่อนให้ AI สร้างโปรแกรม (Step 5)
> อ้างอิง: `docs/ideas.md` (Before AI ของคุณ + Step 2 Review Log ที่คุณเลือกเอง 2 ข้อ)

---

## 1. Problem Statement (ร่าง — คุณแก้เป็นคำของคุณเองก่อน approve)

ผู้ใช้คือนักศึกษาวิศวกรรมไฟฟ้าที่ต้องการเครื่องมือ CLI หาความสัมพันธ์ `ID–VGS` และจุดทำงาน Q-point ของวงจร N-channel JFET self-bias อย่างตรวจสอบได้โดยไม่ต้องคำนวณมือแล้วเสี่ยงผิดหน่วยหรือผิดราก

ปัญหาคือสมการ Shockley ใช้ได้เฉพาะช่วง `V_P <= V_GS <= 0` และสมการ self-bias มักให้สองราก ทำให้เลือก root ที่ไม่ใช่รากทางกายภาพได้ รวมถึงอาจใช้แบบจำลองทั้งที่ `V_DS < V_GS − V_P` ซึ่ง saturation model ไม่ครอบคลุม

ประโยชน์ที่ได้คือโปรแกรมคืนค่าพร้อมหน่วย สถานะ region และ `Warning / Model not applicable` แทนการอ้าง Q-point ที่ผิด พร้อมกราฟที่เห็นจุดตัดระหว่างเส้น JFET กับเส้นโหลดชัดเจน

**เหตุผลที่เลือกขอบเขตนี้:** ทำเป็น CLI + กราฟ 1 รูปให้เสร็จใน 180 นาที ตรงกับ Scope ที่อาจารย์ให้ (Python CLI / Jupyter / Simple Plot) ไม่เพิ่ม Flask/ngspice/GUI/MOSFET และเก็บ `VDD=16 V` ของคุณเป็นเคสเพิ่ม ไม่ไปแทน J4 (`15 V`) ที่อาจารย์บังคับ

---

## 2. Functional Requirements (FR) — 5 ข้อ (อาจารย์ขอ ≥3)

| ID | ความต้องการ | Input | Output |
|---|---|---|---|
| **FR-01** | ตรวจ input ของ transfer | `IDSS(mA), VP(V), VGS(V)` | ค่าใช้ได้ หรือ error (`VP >= 0`, `VGS > 0`, ผิดชนิด/หน่วย) |
| **FR-02** | คำนวณ `ID` ตาม Shockley/cutoff | `IDSS, VP, VGS` | `ID(mA)` + status `valid` / `cutoff` / `invalid` |
| **FR-03** | สร้างชุดจุด transfer curve | `IDSS, VP`, `step_V=0.1` | list `(VGS_V, ID_mA)` สำหรับ `VP <= VGS <= 0` |
| **FR-04** | แก้ self-bias Q-point โดยเลือก **physical root** | `VDD, RD, RS, IDSS, VP` | `IDQ(mA), VGSQ(V), VDSQ(V), status` |
| **FR-05** | ตรวจ operating region + พล็อตกราฟ | ผลจาก FR-03/FR-04 | `outputs/transfer_curve.png` (เส้น JFET + เส้นโหลด `ID=−VGS/RS` + Q-Point) และ `Warning` ถ้า `VDS < VGS−VP` |

> ตาม **Step 2 Q1** ที่คุณเลือก: เส้นโหลดอยู่บนกราฟ `ID–VGS` ด้วย `ID = −VGS / RS` (ไม่ใช่กราฟ `ID–VDS`)

---

## 3. Non-functional Requirements (NFR) — 3 ข้อ (อาจารย์ขอ ≥2)

| ID | ความต้องการ | วิธีตรวจ |
|---|---|---|
| **NFR-01** | **หน่วยชัดเจนตลอดระบบ** ใช้ `mA–kΩ–V` (หรือ SI แต่ต้องแปลงให้สอดคล้อง) | แกนกราฟมี `VGS (V)` / `ID (mA)`; ผลลัพธ์พิมพ์หน่วยกำกับทุกค่า |
| **NFR-02** | **ไม่แสดงผลสำเร็จปลอม** เมื่อ input ผิดหรือโมเดลไม่ครอบคลุม | `VP>=0`, `VGS>0`, `VDS<VGS−VP`, ไม่มี root ในช่วง → error/warning แทน Q-point |
| **NFR-03** | **รันซ้ำได้ด้วยคำสั่งเดียว อ่านโค้ดง่าย** แยก validate/model/solver/plot ออกจากกัน | README มีคำสั่งรันจริง; ฟังก์ชันมีชื่อและ Return แบบมีโครงสร้าง |

---

## 4. Acceptance Criteria (AC) — 7 กรณี (อาจารย์ขอ ≥4)

| ID | Input → Expected Behavior | อ้างอิง |
|---|---|---|
| **AC-01** | `IDSS=8 mA, VP=−4 V, VGS=0 V` → `ID=8.00 mA`, status `valid` | J1 |
| **AC-02** | `IDSS=8, VP=−4, VGS=−4 V` → `ID≈0`, status `cutoff` | J2 |
| **AC-03** | `IDSS=8, VP=−4, VGS=−2 V` → `ID=8(1−(−2/−4))²=2.00 mA` | J3 + แทนค่าสมการ |
| **AC-04** | `VDD=15 V, RD=2 kΩ, RS=1 kΩ, IDSS=8 mA, VP=−4 V` → `IDQ=2.00 mA, VGSQ=−2.00 V, VDSQ=9.00 V`, `9 >= 2` → saturation-valid | **J4 (ฐานของอาจารย์)** |
| **AC-05** | เหมือน AC-04 แต่ `VDD=6 V` → `VDS=0 V < VGS−VP=2 V` → พิมพ์ `Warning / Model not applicable` **ไม่ฟันธง Q-point** | **J5 (ฐานของอาจารย์)** + Step 2 Q2 |
| **AC-06** | `VDD=16 V` (เหมือน AC-04 แต่เปลี่ยน VDD) → `IDQ=2.00 mA, VGSQ=−2.00 V, VDSQ=10.00 V`, `10 >= 2` ✅ | **J-my (โจทย์หัวข้อแรกของคุณ)** |
| **AC-07** | `VP>=0` หรือ `VGS>0` → error message ว่านอกขอบเขต ห้ามคำนวณกำลังสองต่อ | J6 / model limit |

> ใน `docs/validation.md` ต้องมี Expected / Observed / PASS–FAIL จริงจากการรัน และแสดงการแทนค่าอย่างน้อย 1 กรณี transfer (AC-03) + 1 กรณี self-bias (AC-04) พร้อมอธิบายว่าตัดราก `8 mA` ด้วย `VP<=VGS<=0` อย่างไร

---

## 5. Out-of-Scope (ต้องเขียนชัด)

- ไม่ทำ AC small-signal, `gm` เชิงละเอียด, frequency response
- ไม่ทำ MOSFET / BJT / ทรานซิสเตอร์ชนิดอื่น
- ไม่ทำ Web UI / Flask / GUI / ngspice / Playwright / Impeccable
- ไม่ทำ auto-design เลือค่า `R` ให้เอง หรือ optimization
- ไม่รองรับ `VGS > 0` — ให้ error/warning แทนการคำนวณต่อ
- ไม่ใช้ dependency เพิ่มนอกจาก Python standard library + `matplotlib`

---

## 6. Input / Output Contract

### 6.1 ระบบหน่วยที่เลือก

ใช้ **`mA`, `kΩ`, `V`** ตลอด → `ID(mA) × R(kΩ) = V` (ไม่ต้องคูณ 10⁻³)
ถ้าใช้ SI ให้แปลง `mA → A`, `kΩ → Ω` ก่อนคูณ ห้ามผสม

### 6.2 Input

| ตัวแปร | ความหมาย | หน่วย | ช่วง / เงื่อนไข | หมายเหตุ |
|---|---|---:|---|---|
| `IDSS` | กระแสที่ `VGS=0` | mA | `> 0` | บังคับ |
| `VP` | pinch-off voltage `= VGS(off)` | V | `< 0` | ตามที่อาจารย์กำหนด |
| `VGS` | gate–source (โหมด transfer) | V | ใช้ Shockley เมื่อ `VP <= VGS <= 0`; `VGS < VP` = cutoff; `VGS > 0` = invalid | ต้องแยกกรณี |
| `VDD` | แรงดันจ่าย self-bias | V | `> 0` | ฐานของอาจารย์ = 15 V; ของคุณ = 16 V |
| `RD` | drain resistor | kΩ | `>= 0` | 2 kΩ ในโจทย์ |
| `RS` | source resistor | kΩ | `> 0` | 1 kΩ; ตั้ง `VGS = −ID·RS` |
| `RG` | gate resistor (บริบทวงจร) | MΩ | `> 0` | **ไม่เข้าสมการ DC** เพราะ `IG ≈ 0` → `VG ≈ 0` |

### 6.3 Output

| โหมด | Output | Status ที่เป็นไปได้ |
|---|---|---|
| Transfer เดี่ยว | `ID (mA)` | `valid` / `cutoff` / `invalid` |
| Transfer curve | `[(VGS_V, ID_mA), ...]` + `outputs/transfer_curve.png` | `ok` (แกนมีหน่วย + เส้นโหลด + Q-Point) |
| Self-bias | `{IDQ_mA, VGSQ_V, VDSQ_V, status, warning}` | `saturation-valid` / `model-not-applicable` / `cutoff` / `invalid-input` |

### 6.4 กรณีที่ "ไม่ให้คำตอบอย่างน่าเชื่อถือ"

- `VP >= 0` หรือ `VGS > 0` → `invalid-input`
- ไม่มี root ในช่วง `VP <= VGS <= 0` → `invalid-input` / `no-physical-root`
- `VDS < VGS − VP` → `model-not-applicable` + ข้อความ `Warning / Model not applicable` (ห้ามคืนค่าเป็น Q-point ที่เชื่อถือได้)
- input ผิดรูปแบบ → error message บอกสาเหตุ ไม่ใช่ traceback

---

## 7. Architecture / Data Flow

### 7.1 Diagram (Mermaid — ตรงตามตัวอย่างของอาจารย์)

```mermaid
flowchart LR
    A["User Inputs<br/>CLI / Notebook"] --> B["Validate<br/>Units / Ranges<br/>Error ≠ result"]
    B --> C["Transfer Model<br/>ID(VGS) · Curve"]
    B --> D["Self-Bias Solver<br/>Q-point · Region Check"]
    C --> E["Results<br/>Table + Plot<br/>Valid / Warning"]
    D --> E
    D --> W["Warning<br/>Model not applicable"]
    E --> F["Student Verify<br/>Equation + Cases"]
    W --> F
```

> ใช้ Mermaid เพราะ session นี้ไม่มี Skill `diagram-design` (อาจารย์ให้ใช้ Mermaid แทนได้)

### 7.2 Module boundaries และหน้าที่

| โมดูล | รับ | ส่ง | หมายเหตุ |
|---|---|---|---|
| `src/jfet_model.py` | `IDSS, VP, VGS` / `step_V` | `ID` + status / list จุดกราฟ | แยก validate ออกจากคำนวณ; ไม่พิมพ์ผลเอง |
| `src/self_bias.py` | `VDD, RD, RS, IDSS, VP` | dict Q-point + region/warning | แก้สมการแล้ว **ตรวจ physical root `VP<=VGS<=0`** เสมอ |
| `src/main.py` (CLI) | args จากผู้ใช้ | เรียกโมดูลข้างต้น + พิมพ์ผล + เรียก plot | เป็นตัวเดียวที่พิมพ์/เขียนไฟล์ |
| plot helper (อยู่ใน `jfet_model.py`) | points + Q-point | `outputs/transfer_curve.png` | แกน `VGS (V)` / `ID (mA)` + เส้นโหลด + mark Q |

### 7.3 Data contract ระหว่างโมดูล

`main` → `validate(inputs)` → `{IDSS, VP, VGS, VDD, RD, RS}` (หน่วยชัด) → `shockley_id_mA()` / `generate_transfer_curve()` และ `solve_self_bias()` → dict `{idq_mA, vgsq_V, vdsq_V, status, warning}` → `plot_transfer_curve()` + print → นักศึกษาเทียบกับ AC-01…AC-07

### 7.4 Error / Warning flow

`invalid-input` → หยุดแล้วพิมพ์เหตุผล · `cutoff` → `ID≈0` · `model-not-applicable` → พิมพ์ Warning แทน Q-point · `saturation-valid` → พิมพ์ค่าพร้อมหน่วย

---

## 8. Design Decision (เหตุผลที่เลือกโครงสร้างนี้ — รอคุณ approve)

1. **แก้ self-bias ด้วยสมการกำลังสอง + ตรวจช่วง** แทน Bisection: อธิบายได้ง่าย ใช้ stdlib ล้วน และยังตัดรากด้วย `VP<=VGS<=0` ตามที่อาจารย์บังคับ (บรรทัด 251)
2. **กราฟเดียว `ID–VGS`** ตาม Step 2 Q1 ที่คุณเลือก → เห็น Q-Point เป็นจุดตัดของเส้น Shockley กับเส้นโหลด `ID=−VGS/RS` โดยตรง
3. **เก็บ J4/J5 ของอาจารย์เป็นฐาน** แล้วเพิ่ม J-my (`VDD=16`) เป็นเคสที่ 6-7 → ไม่เปลี่ยนโจทย์บังคับ
4. **แยก compute ออกจาก print/plot** → ทดสอบทีละฟังก์ชันได้ และทำ Step 5 (Transfer) ก่อน Step 6 (Self-Bias) ตามลำดับ

---

## 9. Approval (ต้องเขียนเอง — AI ห้ามเซ็นแทน)

> ร่างนี้ยัง **ไม่ approve** จนกว่าคุณจะเติมสองบรรทัดด้านล่างด้วยตัวเอง แล้วค่อยให้ AI เริ่ม Step 5

**Design reviewed and approved by me:** ......................................................................

**เหตุผลสั้น ๆ ที่อนุมัติโครงสร้างนี้:** ..............................................................................

**วันที่:** ....................
