# -*- coding: utf-8 -*-
"""Build formatted Microsoft Word (.docx) for Chapter 3 with embedded 300 DPI figures,
academic three-line tables, and native editable Word OMML equations (3-1)-(3-3)."""
from pathlib import Path
from lxml import etree
from docx import Document

# Reuse formatting, table, figure, header/footer, and OMML helpers from build_ch02_docx
from build_ch02_docx import (
    add_body_paragraph,
    add_figure,
    add_header_footer,
    add_heading,
    add_omml_equation,
    add_three_line_table,
    m_delim,
    m_eq_row,
    m_r,
    m_sub,
    m_sup,
)

BASE = Path(__file__).resolve().parents[1]
OUT_DOCX = BASE / "draft" / "Ch03_面向伺服阀DSP的构件化DSL与契约式编译技术.docx"


def build_document():
    doc = Document()
    add_header_footer(doc)

    add_heading(doc, "第 3 章 面向伺服阀 DSP 的构件化 DSL 与契约式编译技术", 1)

    add_body_paragraph(
        doc,
        "如第 2 章所述，电液伺服阀控制工程兼具复合闭环算法灵活性需求与单点失效高安全边界约束。"
        "若沿用传统底层 C 语言硬编码方式，不仅开发调试周期长、复用困难，而且极易因类型隐式截断、除零或非法内存布局诱发伺服阀误动作 `[5,10]`；"
        "而前代软件 `LM V2.01` 虽然提供了专有功能块编辑能力，却在“功能块模板存在”与“控制器固件可执行”之间缺乏显式契约隔离，"
        "也缺少编译失败产物清理与超大工程输入预算防护。针对上述痛点，本章围绕 `LH` 平台组态逻辑与契约编译层，"
        "系统阐述面向伺服阀数字信号处理器（DSP）的领域特定语言（`LH-DSL`）文法与强类型体系、基于契约式设计的 20 类构件库及三层能力状态模型、"
        "静态语义校验与原子安全发布机制，以及面向海量工程输入的资源预算防护架构。"
    )

    # 3.1
    add_heading(doc, "3.1 伺服控制领域特定语言（LH-DSL）语法与词法设计", 2)
    add_heading(doc, "3.1.1 面向伺服控制语义的 ANTLR4 文法抽象", 3)

    add_body_paragraph(
        doc,
        "工业自动化领域特定语言（Domain-Specific Language, DSL）的设计核心在于以贴近控制工程师思维的抽象语法封装底层硬件指令细节，"
        "同时保证文法无二义性与诊断精确性 `[26,33]`。本文借鉴 IEC 61131-3 结构化文本（Structured Text, ST）工程习惯 `[26]`，"
        "基于 ANTLR4 的自适应 `ALL(*)` 动态预测分析引擎 `[31,32]`，定义了面向伺服阀控制器的 `LH-DSL` 领域文法（`LH.g4` v2.0.1），"
        "其从源码输入到字节码发布的完整编译流水线如图 3.1 所示。"
    )

    add_figure(doc, "fig_3_1_dsl_pipeline.png", "图 3.1 LH-DSL 契约式编译流水线总体架构图")

    add_body_paragraph(doc, "在文法抽象层面，`LH.g4` 围绕伺服控制工程的程序组织单元特征确立了以下四项设计准则：")
    for item in [
        "**（1）程序结构与变量域显式隔离：**顶层程序单元以 `PROGRAM ... END_PROGRAM` 界定，内部强制划分普通变量声明段 `VAR ... END_VAR` 与只读常量声明段 `VAR_CONSTANT ... END_VAR`，在语法层面区分可变运行点与不可变物理标定常数。",
        "**（2）双方向命名参数绑定语法：**为契合电液伺服功能块多输入、多状态输出的特征，功能块实例调用采用显式命名参数绑定语法，以 `:=` 标识输入参数赋值（如 `pid0(Kp := 26.0, Ki := 12.0)`），以 `=>` 标识输出引脚绑定，消除位置传参导致的错位隐患。",
        "**（3）工控专用字面量扩展：**除标准整型、浮点型与布尔型字面量外，词法规则原生支持工控时间字面量（如 `T#500ms`、`T#1m30s`）与十六进制掩码字面量（如 `16#00FF`），直接服务于定时器配置与数字量输入/输出（DI/DO）端口掩码描述。",
        "**（4）语法解析与后端授权解耦：**`LH.g4` 语法层完整覆盖了 `LREAL`、`STRING`、`ARRAY`、`POINTER` 以及 `IF/CASE/FOR/WHILE/REPEAT` 等结构化控制流产生式，使编辑器能够准确解析并高亮工业既有脚本；而上述高阶语法是否允许生成控制指令，则严格交由第 3.2～3.3 节的三层能力契约与静态校验后端分级授权，防止因语法前端缺失而产生晦涩的“假语法错误”。"
    ]:
        add_body_paragraph(doc, item)

    add_heading(doc, "3.1.2 运算符优先级与强类型边界设计", 3)
    add_body_paragraph(
        doc,
        "在表达式求值与类型系统中，隐式类型转换和优先级歧义是嵌入式控制软件引入隐蔽逻辑缺陷的重要根源 `[35,36]`。"
        "为此，本文在 `LH-DSL` 表达式文法与类型模块（`types.py`）中确立了严格的 8 级优先级层次与强类型隔离约束，如表 3.1 所示。"
    )

    add_three_line_table(
        doc,
        "表 3.1 LH-DSL 运算符优先级与类型合法性规则表",
        ["优先级", "运算符 / 语法结构", "结合性", "操作数与结果类型约束", "安全防护语义"],
        [
            ["1（最高）", "括号 (...)、成员访问 .、下标 [...]", "左结合", "显式改变求值次序", "混合优先级未加括号时发出复核告警（不自动改写源文件）"],
            ["2", "一元 NOT、正号 +、负号 -", "右结合", "NOT 仅限 BOOL 逻辑反或整数按位取反", "禁止对 BOOL 施加算术负号"],
            ["3", "乘 *、除 /、取模 MOD", "左结合", "整数除法向零截断；MOD 与被除数同号", "静态拦截除数为 0 与非有限数（NaN/Inf）"],
            ["4", "加 +、减 -", "左结合", "整数或 REAL；禁止 BOOL 参与算术", "常量中间结果限定于 32 位有符号/无符号范围"],
            ["5", "比较 =、<>、<、<=、>、>=", "左结合", "同类数值或可比类型，输出 BOOL", "禁止不同语义大类混比"],
            ["6", "逻辑/位与 AND", "左结合", "BOOL 为逻辑与；整数为按位与", "严禁 BOOL 与整数混用运算"],
            ["7", "逻辑/位异或 XOR", "左结合", "BOOL 为逻辑异或；整数为按位异或", "同层二元左结合"],
            ["8（最低）", "逻辑/位或 OR", "左结合", "BOOL 为逻辑或；整数为按位或", "同层二元左结合"]
        ],
        [1.8, 3.6, 1.4, 4.4, 4.8]
    )

    add_body_paragraph(
        doc,
        "在基础数据类型位宽规范上，`types.py` 显式定义了覆盖 DSP 控制器全寄存器字长的整数表示区间："
        "8 位（`SINT` $[-128, 127]$、`USINT/BYTE` $[0, 255]$）、16 位（`INT` $[-32768, 32767]$、`UINT/WORD` $[0, 65535]$）"
        "以及 32 位（`DINT` $[-2147483648, 2147483647]$、`UDINT/DWORD` $[0, 4294967295]$）；"
        "对于浮点型 `REAL`，`encode_float32` 强制执行有限数（`math.isfinite`）与 IEEE-754 单精度上限（$±3.402823×10^{38}$）核查，"
        "并拒绝布尔值静默转浮点，从源头杜绝无效浮点位模式进入伺服阀控制回路。"
    )

    add_heading(doc, "3.1.3 抽象语法树构建与单单元语法诊断", 3)
    add_body_paragraph(
        doc,
        "多文件组态工程通常将系统初始化、I/O 驱动、PID 闭环控制与安全联锁拆分于多个 `.lh` 源文件之中。"
        "若仅在全部文件拼装完毕后统一报出语法错误，将导致诊断行号发生偏移。为此，编译器前端设计了双层诊断机制："
        "（1）单单元独立语法预检（`validate_unit_syntax`），在多文件拼装前对每个独立单元运行 `LHLexer` 与 `LHParser` 扫描至 `EOF`，"
        "利用自定义 `CollectingErrorListener` 捕获精确到单文件原始行号与列号的词法/语法错误，不执行跨单元语义检查；"
        "（2）随包文法版本锁定与 AST 构建，`compiler.py` 在初始化阶段优先将随发行包分发的 `grammar/LHParser.py` 置于 `sys.path` 首位，"
        "防止宿主 Python 环境中残留的旧版本语法包被静默加载，随后通过访问者模式的 `ASTBuilder` 将具体语法树（CST）规约为强类型的 "
        "`Program`、`VarDeclaration` 与 `FunctionCall` 等抽象语法树节点（`ast_nodes.py`），为后续契约检验提供结构化中间表示。"
    )

    # 3.2
    add_heading(doc, "3.2 构件化功能块库与三层能力契约模型", 2)
    add_heading(doc, "3.2.1 20 类伺服控制功能块构件体系", 3)
    add_body_paragraph(
        doc,
        "遵循 IEC 61131-3 功能块状态封装规范 `[26]` 并吸取工控功能块模型在实现边界上的工程经验教训 `[28,42]`，"
        "本文构建了覆盖电液伺服控制全场景的功能块注册表（`FunctionBlockRegistry`）。"
        "注册表共计收录 140 项功能块定义，按工程职责划分为 20 个独立模块类别，其分类分布与当前契约验证状态如表 3.2 所示。"
    )

    add_three_line_table(
        doc,
        "表 3.2 伺服控制功能块构件库 20 类分类与能力状态统计表",
        ["工程分类", "收录数", "supported", "definitionValid", "典型功能块示例与伺服控制领域职责说明"],
        [
            ["system", "4", "4", "4", "System, Nop, Exception（系统全局配置、空操作与异常处置）"],
            ["pid", "2", "2", "2", "PID, PIDAutoTune（位置/压力闭环 PID 控制与自整定）"],
            ["io", "9", "9", "7", "DrvAI, DrvAO, DrvDI, DrvT2PeriodIn（模拟/数字 I/O 驱动；2 项 Mask 越界被拦截）"],
            ["tso / filter", "5", "0", "0", "TSO, TSOAutoTune, RelayCtrl2, FilterBW（继电自整定、双位控制与巴特沃斯滤波）"],
            ["task / control", "30", "0", "0", "Task, TaskPeriodic, TaskLock, If1, For（多周期任务调度、互斥锁与控制流原语）"],
            ["math / logic / compare", "30", "0", "0", "Add, Abs, Cos, And, Or, GT, EQ（算术运算、布尔逻辑与比较器构件）"],
            ["data / constant / param", "27", "0", "0", "DataRedundancy, IntLimt, FloatLimt, ParamtEngBuild（数据冗余、限幅与参数构建）"],
            ["timer / counter", "10", "0", "0", "TON, TOF, TP, CTU, CTD（延时定时器与加减计数器）"],
            ["safety / comm / display / exca / application", "23", "0", "0", "EXCASFC, FloatOverWatch, CommCANInit, KeyScan（安全监视、总线通信、屏显交互）"],
            ["合计（20 类）", "140", "15", "13", "其余 127 项均受 Fail-Closed 契约保护，禁止生成伪控制码"]
        ],
        [3.6, 1.4, 1.9, 2.3, 6.8]
    )

    add_heading(doc, "3.2.2 基于契约式设计的三层能力状态模型", 3)
    add_body_paragraph(
        doc,
        "传统组态软件在功能块库演进过程中常陷入一个严重误区：只要在注册表中声明了功能块名称（甚至参数表为空），编译器便为其生成占位指令或空操作码，"
        "使用户误以为相关控制逻辑已在下位机生效。针对该安全盲区，本文引入信息物理系统（CPS）契约式设计（Contract-Based Design）的“假设—保证”分层隔离思想 `[37,38]`，"
        "在 `FunctionBlockMeta` 中设计了显式的三层能力状态模型，其逐级判定与拦截逻辑如图 3.2 所示。"
    )

    add_figure(doc, "fig_3_2_capability_contract.png", "图 3.2 三层能力契约状态判定与 Fail-Closed 拦截逻辑图")

    add_body_paragraph(doc, "该模型将功能块能力严格解耦为三个正交层级（通过 `lmc.py --capabilities-json` 与 C++ IDE 实时共享同一状态模型）：")
    for item in [
        "**（1）定义有效层（`definitionValid`）：**由 `definition_errors()` 自动审计。规定除确认无参的 `Nop` 外，任何空参数表功能块均视作契约未定义；同时逐一核查参数名唯一性、方向合法性（`IN`/`OUT`/`IN_OUT`）、数据类型合法性及默认值是否落入声明类型区间。实测中，该层自动检出并拦截了 `DrvT2PeriodIn` 与 `DrvTimeIn` 声明为有符号 `INT` 却配置 `Mask=65535`（超出 `[-32768, 32767]`）的定义级缺陷，使 `definitionValid` 精准收敛为 13 项。",
        "**（2）构造编译层（`compilerHandles`）：**仅表征编译器能够依据静态参数契约完成立即数编码与局部产物生成，明确不等于支持运行时动态变量引用或输出写回；同时规定工程级自定义代码片段（Snippet）仅作编辑模板展示，严禁提升内置功能块的编译能力等级。",
        "**（3）目标执行已验证层（`targetExecutionVerified`）：**表征该功能块字节码已在对应版本的物理 DSP 控制器固件上完成指令语义与时序实机回归验收。在未接入并冻结目标固件指令表之前，全量功能块的该字段保持 `false`，确保“软件本地通过”绝不冒充“现场真机已验收”。"
    ]:
        add_body_paragraph(doc, item)

    add_heading(doc, "3.2.3 运行时字段显式布局与非重叠静态验证", 3)
    add_body_paragraph(
        doc,
        "为消除编译器代码生成阶段自行累加字节宽度与符号表偏移不一致的潜在内存踩踏隐患，本文在 `registry.py` 中引入显式本地内存字段模型 `RuntimeFieldDef`"
        "（包含字段名、类型、起始偏移 $o_i$、占用大小 $s_i$ 与方向），并实现独立的静态布局验证器 `validate_runtime_layout`。"
        "给定功能块实例分配的内存单元总容量 $M$（`memory_size`），任意合法字段集合 $\{f_i = (o_i, s_i)\}_{i=1}^k$ 必须同时满足边界约束与区间互斥约束："
    )

    # (3-1)
    oi = m_sub(m_r("o", "i"), m_r("i", "i"))
    oj = m_sub(m_r("o", "i"), m_r("j", "i"))
    si = m_sub(m_r("s", "i"), m_r("i", "i"))
    sj = m_sub(m_r("s", "i"), m_r("j", "i"))
    c1 = oi + m_r(" ≥ 0,  ", "p") + si + m_r(" > 0,  ", "p") + oi + m_r(" + ", "p") + si + m_r(" ≤ M,   ∀i ∈ {1,…,k}", "p")
    c2 = m_r("[", "p") + oi + m_r(", ", "p") + oi + m_r(" + ", "p") + si + m_r(") ∩ [", "p") + oj + m_r(", ", "p") + oj + m_r(" + ", "p") + sj + m_r(") = ∅,   ∀i ≠ j", "p")
    add_omml_equation(doc, m_delim(m_eq_row([c1, c2]), "{", ""), "(3-1)")
    add_body_paragraph(
        doc,
        "式中：$o_i$ 为第 $i$ 个运行时字段的局部内存起始偏移量（单元）；$s_i$ 为该字段占用的内存单元长度（单元）；$M$ 为所属功能块实例的总内存容量（单元）。"
        "`list` 与 `typ` 辅助产物共享同一经式（3-1）校验的布局模型，一旦出现负偏移、容量越界或区间重叠，注册表加载阶段即刻抛出异常阻断编译，其拦截机理如图 3.3 所示。",
        indent=False
    )

    add_figure(doc, "fig_3_3_runtime_field_layout.png", "图 3.3 运行时字段内存布局与越界/重叠静态校验示意图")

    # 3.3
    add_heading(doc, "3.3 静态语义校验、字节码生成与原子安全发布机制", 2)
    add_heading(doc, "3.3.1 面向工控语义的静态求值与 Fail-Closed 拒绝策略", 3)
    add_body_paragraph(
        doc,
        "正如相关静态分析研究所指出的，通用 IT 静态分析器难以准确刻画工控语言特有的位宽补码、截断语义与扫描周期约束 `[35,36,40,41]`。"
        "本文在 `CodeGenerator` 中针对电液伺服常量表达式求值与语言边界实现了领域定制的静态校验器："
    )
    add_body_paragraph(
        doc,
        "**（1）目标位宽补码与溢出校验：**所有整数常量二元运算的中间结果均严格限制在 32 位有符号/无符号可表示范围内，并在最终赋值或传参前核验是否落入目标变量声明类型区间。"
        "针对按位取反运算 `NOT x`，依据目标整型位宽 $w ∈ \{8, 16, 32\}$（无上下文约束时默认有符号 32 位）按式（3-2）执行精确求反："
    )

    # (3-2)
    mask = m_delim(m_sup(m_r("2", "p"), m_r("w", "i")) + m_r(" − 1", "p"))
    xm = m_delim(m_r("x mod ", "p") + m_sup(m_r("2", "p"), m_r("w", "i")))
    inv = m_delim(mask + m_r(" − ", "p") + xm)
    b1 = mask + m_r(" − x,   目标类型为无符号整型", "p")
    b2 = inv + m_r(" − ", "p") + m_sup(m_r("2", "p"), m_r("w", "i")) + m_r("·I[", "p") + inv + m_r(" ≥ ", "p") + m_sup(m_r("2", "p"), m_r("w−1", "i")) + m_r("],   有符号整型", "p")
    eq32 = m_sub(m_r("bitnot", "p"), m_r("w", "i")) + m_delim(m_r("x", "i")) + m_r(" = ", "p") + m_delim(m_eq_row([b1, b2]), "{", "")
    add_omml_equation(doc, eq32, "(3-2)")
    add_body_paragraph(
        doc,
        "式中：$w$ 为目标整型位宽（bit）；$I[·]$ 为示性函数，当最高符号位为 1 时映射为对应二进制补码负值。"
        "此外，整数除法严格执行向零截断，`MOD` 运算保证余数与被除数同号；对于除零与非有限浮点常量均在编译期立即拒绝。",
        indent=False
    )

    add_body_paragraph(
        doc,
        "**（2）语言边界 Fail-Closed 安全拒绝：**对于尚未获得对应 LH 固件指令表与 ABI 契约认证的语言特性"
        "（包括 `LREAL` 双精度防静默缩窄、`STRING`、`TIME/DATE/DT/TOD`、`ARRAY` 下标寻址、`IF/CASE/FOR/WHILE/REPEAT` 控制流跳转、"
        "非常量变量写回以及输出引脚绑定 `=>`），编译器严格拒绝“生成空指令、跳过控制分支或按整数充当内存地址”等危险妥协，而是明确中止编译并输出可定位错误。"
    )

    add_heading(doc, "3.3.2 字节码发射与未确认执行产物隔离", 3)
    add_body_paragraph(
        doc,
        "通过全部语义与契约校验的 AST 节点交由 `CodeGenerator` 与 `CodeEmitter` 生成控制器目标字节码及配套辅助文件，形成四联编译产物："
        "`.code` 文件存放 DSP 控制器可识别的功能块类型编号、分配地址与编码后参数序列（`REAL` 常量经 `encode_float32` 转换为大端 IEEE-754 单精度 32 位无符号整数位模式）；"
        "`.list` 与 `.typ` 文件分别记录指令清单与运行期符号字段布局描述；`.rep` 编译报告记录总错误数、编译模式及 `target_execution_confirmed` 确认标记。"
        "针对仅包含常量标量赋值等尚未完成目标固件写回认证的合法编译产物，编译器在产物头显式注入 `UNCONFIRMED_EXECUTION_MARKER` 并置位 `compileOnly` 标志，"
        "向 IDE 与下载管理器明确声明“仅本地编译检查通过，禁止下发或执行”，从而在编译层与通信层之间建立起一道防误下载隔离墙。"
    )

    add_heading(doc, "3.3.3 原子落盘与编译失败产物回滚保护", 3)
    add_body_paragraph(
        doc,
        "若编译器直接以覆盖写方式更新输出文件，一旦编译中途遭遇电源中断、用户主动取消或后续阶段语义报错，目标目录将残留半截字节码或历史旧版本 `.code` 文件，"
        "极易导致操作员误将过期程序下载至伺服控制器。为此，本文在 `artifacts.py` 中构建了三层产物发布安全防线："
        "（1）路径身份互斥校验（`validate_outputs`），利用 `same_file` 规范化比对，禁止 `.code/.list/.typ/.rep` 输出路径与输入 `.lh` 源文件相同或相互冲突，亦禁止覆盖目录；"
        "（2）独占临时文件原子落盘（`atomic_write`），所有产物均先通过 `tempfile.mkstemp` 在目标目录创建独占临时文件，写入后显式执行 `flush()` 与系统级 `os.fsync()` 强制刷盘，再调用原子操作 `os.replace()` 替换目标文件，异常路径下自动清理临时残余；"
        "（3）失败确定性回滚清理（`_cleanup_output_on_failure`），只要编译过程发生语法错误、契约拒绝或异常中断，编译器立即按确定性清单清除目标路径下可能遗留的历史 `.code`、`.list` 与 `.typ` 文件（绝不递归删目录且保护源文件），同时保留 `.rep` 诊断报告供排错溯源。"
    )

    # 3.4
    add_heading(doc, "3.4 面向海量组态工程的编译输入资源预算防护", 2)
    add_heading(doc, "3.4.1 多维资源预算会话模型", 3)
    add_body_paragraph(
        doc,
        "在实际工业工程中，若用户误选超大日志文件、网络共享目录下的异常巨型脚本或包含数百个冗余文件的工作区并触发编译，"
        "极易引发编译器内存暴涨（OOM）甚至 IDE 主界面长时间假死。本文在 C++ 编译准备层（`src/common/InputBudget.h`）设计了面向编译输入全过程的资源预算会话模型 `InputBudget::Session`。"
        "对于任意一次待编译工程输入集合 $F = \{f_1, f_2, …, f_n\}$，其合法准入必须同时满足以下五维资源预算约束："
    )

    # (3-3)
    r31 = m_r("n ≤ ", "p") + m_sub(m_r("N", "i"), m_r("file", "p")) + m_r(" = 256,   max ", "p") + m_r("size(", "p") + m_sub(m_r("f", "i"), m_r("i", "i")) + m_r(") ≤ ", "p") + m_sub(m_r("B", "i"), m_r("file", "p")) + m_r(" = 2 MiB", "p")
    r32 = m_r("∑ size(", "p") + m_sub(m_r("f", "i"), m_r("i", "i")) + m_r(") ≤ ", "p") + m_sub(m_r("B", "i"), m_r("total", "p")) + m_r(" = 8 MiB,   ", "p") + m_sub(m_r("B", "i"), m_r("map", "p")) + m_r(" ≤ 128 MiB,   ", "p") + m_sub(m_r("T", "i"), m_r("prep", "p")) + m_r(" < 120 s", "p")
    add_omml_equation(doc, m_delim(m_eq_row([r31, r32]), "{", ""), "(3-3)")
    add_body_paragraph(
        doc,
        "式中：$n$ 为参与本次编译的去重输入文件总数；$\\mathrm{size}(f_i)$ 为第 $i$ 个文件的字节长度；"
        "$B_{\\mathrm{map}}$ 为编译准备阶段派生源映射表占用的内存预算上限；$T_{\\mathrm{prep}}$ 为输入准备会话总持续时间。"
        "同时，当单文件体积超过 256 KiB 预览阈值时，IDE 默认仅以只读截断模式预览前 256 KiB 内容并禁止直接保存覆盖原文件，仅允许用户在不超过 2 MiB 上限时显式选择完整编辑。各安全阈值与超限处置策略如表 3.3 所示。",
        indent=False
    )

    add_three_line_table(
        doc,
        "表 3.3 编译输入资源预算与安全防护阈值配置表",
        ["预算保护维度", "保护阈值", "触发检查阶段", "超限处置策略（Fail-Closed）"],
        [
            ["编辑器安全只读预览", "256 KiB", "文件打开加载时", "默认只读预览前 256 KiB 并标注截断，禁止保存覆盖原文件"],
            ["单文件输入大小上限", "2 MiB", "preflight 预检及分块读取期", "拒绝本次构建（INPUT_FILE_BUDGET），保留编辑区与既有产物"],
            ["参与编译总字节上限", "8 MiB", "preflight 及增量累加期", "拒绝本次构建（INPUT_TOTAL_BUDGET）"],
            ["参与编译文件数上限", "256 个", "路径去重计数阶段", "拒绝本次构建（INPUT_FILE_COUNT_BUDGET）"],
            ["派生源映射内存预算", "128 MiB", "源码行号映射构建期", "拒绝构建（INPUT_MAPPING_BUDGET）"],
            ["输入准备总超时期限", "120 s", "每次分块读取与检查点", "超时中止（INPUT_PREPARATION_TIMEOUT）"]
        ],
        [4.0, 2.0, 3.8, 6.2]
    )

    add_heading(doc, "3.4.2 分块有界读取、路径 TOCTOU 防护与可取消异步调度", 3)
    add_body_paragraph(
        doc,
        "为使上述预算机制在复杂并发与文件系统环境下具备真实抗干扰能力，本文进一步在 `InputBudget` 与 `DSLCompilerAsync` 中集成了三项底层安全防护："
        "（1）64 KiB 分块有界读取与协作取消：`readBounded` 摒弃一次性 `readAll()` 方式，改用 64 KiB 缓冲区循环分块读取文件，并在每个分块边界实时轮询原子取消标志 `std::atomic_bool` 与剩余字节预算，确保用户点击取消或遭遇慢速网络磁盘时能够毫秒级中断退出；"
        "（2）防符号链接与 TOCTOU 竞态防护：在预检与实际打开文件两个时机，均调用 `PathSecurityUtils::isLinkOrReparsePoint` 拒绝符号链接与重解析点，并比对打开前后的 `canonicalFilePath()` 规范路径及非常规顺序设备标志（`isSequential()`），有效防御“检查时间与使用时间差（TOCTOU）”引发的恶意文件替换或预算绕过；"
        "（3）后台异步编译与窗口安全排水：编译输入准备与 Python 编译器子进程调用均封装于 `DSLCompilerAsync` 后台工作线程，主窗口关闭时自动触发取消并安全等待后台线程排空退出。完整输入预算防护与失败原子回滚交互时序如图 3.4 所示。"
    )

    add_figure(doc, "fig_3_4_input_budget_rollback.png", "图 3.4 编译输入资源预算防护与失败原子回滚时序图")

    # 3.5
    add_heading(doc, "3.5 本章小结", 2)
    add_body_paragraph(
        doc,
        "本章围绕电液伺服阀控制对编程语言灵活性与高安全边界的双重诉求，系统构建了面向伺服阀 DSP 的构件化 DSL 与契约式编译技术体系："
        "在前端基于 ANTLR4 `LH.g4` 确立了 8 级优先级、强类型隔离与单单元诊断机制；在构件库层面提出了区分定义有效、构造编译支持与目标执行已验证的三层能力契约模型及显式非重叠运行时字段校验，"
        "从机制上杜绝了“模板存在即视为可执行”的行业隐患；在编译后端实现了目标位宽补码/溢出静态校验、`compileOnly` 隔离标识、`fsync` 原子落盘与失败产物回滚清理，"
        "并结合 `InputBudget::Session` 防御了超大工程输入与路径 TOCTOU 风险。下一章将围绕编译产物向物理控制器的可信下发、现场多协议通信以及在线断点与参数整定机制展开深入论述。"
    )

    doc.save(str(OUT_DOCX))
    print("Saved:", OUT_DOCX)


if __name__ == "__main__":
    build_document()
