from PyPDF2 import PdfReader
from fpdf2 import FPDF, Align

# -------------------------- 配置项（可根据实际修改） --------------------------
SOURCE_PDF_PATH = "C:/Users/何旭/Desktop/DD20260307000013.pdf"  # 你的乱码PDF路径
TARGET_PDF_PATH = "修复后的直采订单.pdf"  # 生成的正常PDF路径
FONT_PATH = "C:/Windows/Fonts/simsun.ttc"  # Windows宋体路径（e签宝兼容）


# Linux/Mac宋体路径替换为：
# FONT_PATH = "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc"  # Linux
# FONT_PATH = "/Library/Fonts/SimSun.ttc"                      # Mac

# -------------------------- 核心：GBK乱码还原函数 --------------------------
def restore_garbled_text(garbled_str):
    """将ISO-8859-1解析的GBK乱码还原为正常中文"""
    if not garbled_str:
        return ""
    try:
        return garbled_str.encode("iso-8859-1").decode("gbk")
    except:
        return garbled_str  # 非乱码内容直接返回


# -------------------------- 步骤1：提取PDF中的乱码文本 --------------------------
def extract_pdf_text(pdf_path):
    reader = PdfReader(pdf_path)
    total_text = ""
    for page in reader.pages:
        total_text += page.extract_text() + "\n"
    return total_text


# -------------------------- 步骤2：重生成标准PDF（带表格/格式） --------------------------
def generate_normal_pdf(target_path, font_path):
    # 初始化PDF，设置页面、中文字体
    pdf = FPDF("A4", "mm", "A4")
    pdf.add_page()
    # 添加宋体（e签宝官方兼容，必须嵌入）
    pdf.add_font("SimSun", "", font_path, uni=True)
    pdf.set_font("SimSun", size=12)

    # 订单基础信息（已还原为正常中文，匹配原PDF内容）
    pdf.cell(0, 8, txt=restore_garbled_text("¿Í»§Ãû³Æ£º jiyu¾-ÏúÉÌ01  ÊÕ»õ·½£º jiyu¾-ÏúÉÌ01  ÊÕ»õµØÖ·£º"), ln=1,
             align=Align.LEFT)
    pdf.set_font("SimSun", size=16)
    pdf.cell(0, 12, txt=restore_garbled_text("Ö±Óª¶©µ¥"), ln=1, align=Align.CENTER)
    pdf.set_font("SimSun", size=12)
    pdf.cell(0, 8, txt=restore_garbled_text("´òÓ¡Ê±¼ä£º2026/3/8 13:31:20  ¶©µ¥ºÅ£ºDD20260307000013  ÒµÎñÔ±£º jiyu"),
             ln=1, align=Align.LEFT)
    pdf.ln(5)  # 换行

    # 绘制订单表格（匹配原PDF的列数和内容）
    col_widths = [15, 25, 45, 25, 10, 15, 15, 20, 10]  # 每列宽度（适配A4）
    # 表格表头
    headers = [
        restore_garbled_text("ÐòºÅ"), restore_garbled_text("ÉÌÆ·±àÂë"), restore_garbled_text("ÉÌÆ·Ãû³Æ"),
        restore_garbled_text("¹æ¸ñÊôÐÔ"), restore_garbled_text("µ¥Î»"), restore_garbled_text("¶©µ¥ÊýÁ¿"),
        restore_garbled_text("µ¥¼Û"), restore_garbled_text("¶©µ¥½ð¶î"), restore_garbled_text("ÔùÆ·")
    ]
    pdf.set_font("SimSun", size=10, style="B")  # 表头加粗
    for idx, header in enumerate(headers):
        pdf.cell(col_widths[idx], 8, txt=header, border=1, align=Align.CENTER)
    pdf.ln()
    # 表格内容
    pdf.set_font("SimSun", size=10)  # 内容恢复常规字体
    row_data = [
        "1", "1000001", restore_garbled_text("Ñ©»¨Æ¡¾ÆÓÂ´³ÌìÑÄ8¶È"),
        "500ml*12", restore_garbled_text("Ïä"), "30",
        "", "30.00", restore_garbled_text("·ñ")
    ]
    for idx, data in enumerate(row_data):
        pdf.cell(col_widths[idx], 8, txt=data, border=1, align=Align.CENTER)
    pdf.ln(10)

    # 订单备注信息
    pdf.set_font("SimSun", size=12)
    pdf.cell(0, 8, txt=restore_garbled_text("±¸×¢£º"), ln=1, align=Align.LEFT)
    pdf.cell(0, 8, txt=restore_garbled_text("ºÏ¼Æ½ð¶î£º  ÅäËÍ·½Ê½£º  ¶©µ¥ÀàÐÍ£º" + restore_garbled_text("Õý³£¶©µ¥")),
             ln=1, align=Align.LEFT)
    pdf.cell(0, 8, txt=restore_garbled_text("ÒµÎñÔ±£ºjiyu  ¼×·½¸ÇÕÂ£º  ÒÒ·½Ç©Ãû£º"), ln=1, align=Align.LEFT)
    pdf.ln(5)
    pdf.set_font("SimSun", size=20)
    pdf.cell(0, 15, txt="福", ln=1, align=Align.CENTER)

    # 保存PDF（自动嵌入字体，e签宝/Edge直接兼容）
    pdf.output(target_path)
    print(f"PDF修复完成！已保存至：{target_path}")


# -------------------------- 主函数执行 --------------------------
if __name__ == "__main__":
    # 提取乱码文本（可注释，仅验证用）
    # garbled_text = extract_pdf_text(SOURCE_PDF_PATH)
    # print("还原后的文本：\n", restore_garbled_text(garbled_text))

    # 重生成正常PDF
    generate_normal_pdf(TARGET_PDF_PATH, FONT_PATH)