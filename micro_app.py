import streamlit as st
import pandas as pd
import random
from datetime import datetime, timedelta
import json
import socket

# 页面配置
st.set_page_config(
    page_title="微生物检验智能案例系统",
    page_icon="🦠",
    layout="wide"
)

# 初始化session state
if 'current_case' not in st.session_state:
    st.session_state.current_case = None
if 'case_stage' not in st.session_state:
    st.session_state.case_stage = 0
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'case_history' not in st.session_state:
    st.session_state.case_history = []
if 'quiz_mode' not in st.session_state:
    st.session_state.quiz_mode = False
if 'current_question' not in st.session_state:
    st.session_state.current_question = None
if 'user_answer' not in st.session_state:
    st.session_state.user_answer = ""
if 'show_answer' not in st.session_state:
    st.session_state.show_answer = False

# 标题
st.title("🦠 微生物检验智能案例系统 - 临床教学版")
st.markdown("---")

# ========== 详细病例模板库 ==========
DETAILED_CASES = {
    "社区获得性肺炎_肺炎链球菌": {
        "case_name": "老年男性社区获得性肺炎病例",
        "history": """
            患者，张某，男性，72岁，退休工人。于3天前受凉后出现发热，体温最高39.2℃，伴畏寒、寒战。咳嗽明显，为阵发性连声咳，咳少量铁锈色痰，不易咳出。自觉右侧胸痛，深呼吸时加重。无咯血、盗汗。
            
            既往史：高血压病史10年，血压控制可；慢性阻塞性肺疾病（COPD）病史5年，平时有活动后气促；否认糖尿病、心脏病史。吸烟史40年，20支/天。
            
            入院查体：T 38.8℃，P 98次/分，R 24次/分，BP 145/85mmHg。神志清，急性病容。口唇无发绀。气管居中，右侧呼吸运动减弱，右下肺叩诊浊音，可闻及支气管呼吸音及细湿啰音。心率98次/分，律齐，各瓣膜听诊区未闻及病理性杂音。腹软，无压痛。
            
            初步诊断：社区获得性肺炎
            送检标本：痰液、血培养
        """,
        "quiz_questions": [
            {
                "q": "根据患者咳铁锈色痰、右下肺实变体征，最可能的病原菌是什么？",
                "a": "肺炎链球菌",
                "explain": "铁锈色痰是肺炎链球菌肺炎的特征性表现，大叶性实变体征也符合肺炎链球菌感染特点。"
            },
            {
                "q": "该患者的COPD病史对选择经验性抗生素有何影响？",
                "a": "需要考虑耐药肺炎链球菌可能，应选用覆盖耐药菌的抗生素如头孢曲松或呼吸喹诺酮类",
                "explain": "COPD患者常有反复感染和抗生素使用史，肺炎链球菌耐药风险增加，应选择高级别抗生素。"
            },
            {
                "q": "肺炎链球菌的毒力因子主要是什么？它有什么作用？",
                "a": "荚膜多糖，具有抗吞噬作用",
                "explain": "荚膜是肺炎链球菌的主要毒力因子，可抵抗宿主吞噬细胞的吞噬作用，有利于细菌在体内繁殖。"
            },
            {
                "q": "如果痰涂片革兰染色看到什么形态的细菌可以支持诊断？",
                "a": "矛头状、成双排列的革兰阳性双球菌，有荚膜",
                "explain": "肺炎链球菌在痰涂片中典型形态为矛头状革兰阳性双球菌，钝端相对，周围可见不着色的荚膜。"
            }
        ]
    },
    
    "尿路感染_大肠埃希菌": {
        "case_name": "青年女性急性肾盂肾炎病例",
        "history": """
            患者，李某，女性，28岁，公司职员。因"尿频、尿急、尿痛3天，发热1天"就诊。3天前无明显诱因出现尿频（白天10余次），尿急，排尿时尿道烧灼感。1天前出现寒战、高热，体温达39.5℃，伴右侧腰痛，恶心但未呕吐。
            
            既往史：既往体健，否认高血压、糖尿病史。已婚，孕1产1。否认药物过敏史。否认近期导尿或器械操作史。
            
            入院查体：T 39.2℃，P 110次/分，R 20次/分，BP 120/75mmHg。急性热病容，神志清。心肺查体未见异常。腹部平软，右肾区明显叩击痛，左侧阴性。膀胱区无隆起，轻压痛。
            
            实验室检查：血常规WBC 15.8×10⁹/L，N 85%，CRP 86mg/L。尿常规：外观浑浊，WBC +++，RBC +，蛋白 +，亚硝酸盐阳性。
            
            初步诊断：急性肾盂肾炎
            送检标本：清洁中段尿培养、血培养
        """,
        "quiz_questions": [
            {
                "q": "根据患者临床表现和尿常规结果，最可能的病原菌是什么？为什么？",
                "a": "大肠埃希菌，因为尿亚硝酸盐阳性提示革兰阴性杆菌感染，大肠埃希菌是尿路感染最常见病原菌",
                "explain": "大肠埃希菌占社区获得性尿路感染的80%以上，其产生的硝酸盐还原酶可将硝酸盐还原为亚硝酸盐，导致尿亚硝酸盐阳性。"
            },
            {
                "q": "该患者的临床表现符合上尿路感染还是下尿路感染？判断依据是什么？",
                "a": "上尿路感染（肾盂肾炎），依据：发热、寒战、肾区叩痛",
                "explain": "肾盂肾炎除了膀胱刺激症状外，还有全身感染表现（发热、寒战）和局部体征（肾区叩痛）。"
            },
            {
                "q": "大肠埃希菌的主要毒力因子有哪些？与尿路感染相关的是哪个？",
                "a": "菌毛（P菌毛）、荚膜、内毒素等；与尿路感染相关的主要是P菌毛，可黏附于尿道上皮细胞",
                "explain": "P菌毛能识别并结合尿道上皮细胞表面的糖脂受体，使细菌定植于尿路，是引起肾盂肾炎的重要毒力因子。"
            },
            {
                "q": "如果该患者反复发生尿路感染，应考虑哪些易感因素？",
                "a": "解剖结构异常（如膀胱输尿管反流）、结石、糖尿病、妊娠、导尿等",
                "explain": "反复尿路感染需排查有无解剖或功能异常，女性还应注意避孕方式（如杀精剂可改变阴道菌群）。"
            },
            {
                "q": "经验性治疗应选用哪类抗生素？为什么？",
                "a": "第三代头孢菌素或氟喹诺酮类，能覆盖革兰阴性杆菌且尿中浓度高",
                "explain": "肾盂肾炎需静脉给药，选用尿中浓度高的抗生素，同时要考虑当地大肠埃希菌耐药情况。"
            }
        ]
    },
    
    "血流感染_金黄色葡萄球菌": {
        "case_name": "青年男性导管相关血流感染病例",
        "case_name": "青年男性导管相关血流感染病例",
        "history": """
            患者，王某，男性，35岁。因"急性淋巴细胞白血病"行化疗，经右锁骨下静脉置管。置管后第8天突发寒战、高热，体温达40℃，伴头痛、肌肉酸痛。立即予物理降温并抽取血培养。
            
            既往史：确诊急性淋巴细胞白血病3个月，已完成2个疗程化疗。否认高血压、糖尿病史。否认药物过敏史。
            
            入院查体：T 39.8℃，P 128次/分，R 26次/分，BP 100/60mmHg。精神萎靡，皮肤可见散在瘀点。右锁骨下静脉穿刺点周围皮肤略红，有少量分泌物，无波动感。心肺腹查体未见明显异常。
            
            实验室检查：血常规WBC 0.8×10⁹/L（化疗后骨髓抑制期），N 20%，Hb 85g/L，PLT 45×10⁹/L。CRP 156mg/L，PCT 8.5ng/mL。
            
            初步诊断：导管相关性血流感染
            送检标本：血培养（经外周静脉和导管分别采集）、导管尖端培养
        """,
        "quiz_questions": [
            {
                "q": "根据患者临床表现和基础病，最可能的病原菌是什么？",
                "a": "金黄色葡萄球菌（包括凝固酶阴性葡萄球菌和金黄色葡萄球菌）",
                "explain": "导管相关性血流感染最常见的病原菌是凝固酶阴性葡萄球菌（如表皮葡萄球菌）和金黄色葡萄球菌，尤其是免疫抑制患者。"
            },
            {
                "q": "如何判断导管是感染源而不是继发感染？",
                "a": "同时从导管和外周静脉采血做定量培养，导管血菌落数＞外周血5倍以上，或导管血阳性报警时间比外周血早2小时以上",
                "explain": "导管相关血流感染的诊断标准：有导管留置，至少1次血培养阳性，且导管尖端培养与外周血培养为同一菌种。"
            },
            {
                "q": "金黄色葡萄球菌的主要毒力因子有哪些？与该患者临床表现相关的是哪个？",
                "a": "凝固酶、溶血素、杀白细胞素、肠毒素、TSST-1等；该患者高热、低血压可能与中毒休克综合征毒素（TSST-1）有关",
                "explain": "TSST-1是一种超抗原，可非特异性激活大量T细胞，释放大量细胞因子，导致高热、皮疹、低血压甚至休克。"
            },
            {
                "q": "如果血培养报阳，革兰染色显示葡萄串状革兰阳性球菌，下一步应如何处理导管？",
                "a": "对于金黄色葡萄球菌感染，应尽快拔除导管；对于凝固酶阴性葡萄球菌，可考虑抗生素封管治疗",
                "explain": "金黄色葡萄球菌导管相关感染易导致转移性感染灶（如心内膜炎、骨髓炎），一般推荐拔管。凝固酶阴性葡萄球菌毒力较弱，可尝试保留导管。"
            },
            {
                "q": "该患者处于骨髓抑制期，对治疗有何影响？",
                "a": "中性粒细胞缺乏患者感染风险高，临床表现不典型，需广谱强效抗生素覆盖，必要时加用G-CSF",
                "explain": "粒细胞缺乏患者感染时炎症反应可能不典型，但病情进展快，需经验性覆盖MRSA和革兰阴性杆菌。"
            }
        ]
    },
    
    "结核病_结核分枝杆菌": {
        "case_name": "青年男性肺结核病例",
        "history": """
            患者，刘某，男性，26岁，大学生。因"咳嗽、咳痰2月余，咯血1天"就诊。2个月前无明显诱因出现咳嗽，初为干咳，后咳少量白色黏痰，伴午后低热（37.5-38℃），夜间盗汗，乏力，食欲减退，体重下降约5kg。1天前突然咯出约50ml鲜血，伴胸闷、气促。
            
            既往史：既往体健，否认高血压、糖尿病史。无吸烟史。近期无外出史。同宿舍同学无类似症状。
            
            入院查体：T 37.8℃，P 92次/分，R 20次/分，BP 115/75mmHg。消瘦体型，神志清。双肺呼吸音粗，右肺尖可闻及少量湿啰音。心率92次/分，律齐。腹软，无压痛。颈部可触及数枚黄豆大小淋巴结，质韧，无压痛。
            
            辅助检查：胸部X线示右上肺斑片状阴影，密度不均，可见薄壁空洞。结核菌素试验（PPD）强阳性。痰抗酸染色阳性。
            
            初步诊断：肺结核（空洞型）
            送检标本：痰涂片抗酸染色、痰培养、GeneXpert MTB/RIF
        """,
        "quiz_questions": [
            {
                "q": "根据患者的临床表现，考虑什么诊断？哪些症状是结核中毒症状？",
                "a": "肺结核；结核中毒症状包括午后低热、盗汗、乏力、食欲减退、体重下降",
                "explain": "结核病常有慢性消耗性表现，称为结核中毒症状，是结核菌毒素和机体免疫反应所致。"
            },
            {
                "q": "痰抗酸染色阳性，是否就能确诊为结核分枝杆菌感染？为什么？",
                "a": "不能完全确诊，因为非结核分枝杆菌（NTM）也可抗酸染色阳性，需进一步做菌种鉴定",
                "explain": "抗酸染色只能说明是分枝杆菌，但不能区分结核分枝杆菌和非结核分枝杆菌，需通过培养、分子检测或菌种鉴定明确。"
            },
            {
                "q": "GeneXpert MTB/RIF检测有哪些优势？它还能同时检测什么？",
                "a": "快速（2小时内出结果）、可同时检测利福平耐药，灵敏度高于涂片",
                "explain": "GeneXpert可同时检测结核菌和利福平耐药基因（rpoB基因突变），对早期发现耐药结核非常重要。"
            },
            {
                "q": "该患者出现咯血，可能的原因是什么？应如何处理？",
                "a": "可能为空洞内血管破裂或支气管动脉破裂；应让患者卧床休息、头偏向一侧，监测生命体征，必要时介入治疗",
                "explain": "肺结核空洞壁常有Rasmussen动脉瘤，破裂可导致致命性大咯血。少量咯血可保守治疗，大量咯血需紧急处理。"
            },
            {
                "q": "一线抗结核方案是什么？治疗中应注意哪些不良反应？",
                "a": "2HRZE/4HR（异烟肼、利福平、吡嗪酰胺、乙胺丁醇强化2月，异烟肼、利福平巩固4月）；注意肝功能损害、视神经炎（乙胺丁醇）、高尿酸血症（吡嗪酰胺）",
                "explain": "抗结核治疗需遵循早期、联合、规律、全程的原则，定期监测肝功能、视力等。"
            },
            {
                "q": "该患者的密切接触者（如室友）应如何处理？",
                "a": "进行结核菌素试验或IGRA筛查，胸部X线检查，有感染者需预防性治疗",
                "explain": "肺结核是呼吸道传染病，密切接触者感染风险高，应进行筛查和随访。"
            }
        ]
    },
    
    "细菌性脑膜炎_肺炎链球菌": {
        "case_name": "老年男性细菌性脑膜炎病例",
        "history": """
            患者，赵某，男性，68岁，退休教师。因"发热、头痛2天，意识模糊半天"急诊入院。2天前无明显诱因出现发热，体温39℃，伴剧烈头痛，呈持续性全头痛，恶心，呕吐2次（喷射状）。半天前家属发现其反应迟钝，言语混乱，急诊来院。
            
            既往史：高血压病史10年，2型糖尿病史5年。1个月前因"左侧中耳炎"曾口服抗生素治疗（具体不详）。否认头部外伤史。
            
            入院查体：T 39.5℃，P 110次/分，R 22次/分，BP 150/90mmHg。嗜睡状，呼唤能睁眼，对答不切题。颈强直，Kernig征阳性，Brudzinski征阳性。双侧瞳孔等大等圆，对光反射灵敏。眼底检查见视乳头边界模糊。
            
            辅助检查：血常规WBC 22×10⁹/L，N 92%，CRP 180mg/L，PCT 12ng/mL。头颅CT未见明显异常。
            
            初步诊断：细菌性脑膜炎
            送检标本：脑脊液（生化、常规、涂片、培养）、血培养
        """,
        "quiz_questions": [
            {
                "q": "根据患者年龄、基础病和中耳炎病史，最可能的病原菌是什么？",
                "a": "肺炎链球菌，因为老年人、糖尿病、中耳炎都是肺炎链球菌脑膜炎的易感因素",
                "explain": "肺炎链球菌是成人社区获得性脑膜炎最常见病原菌，尤其在有中耳炎、鼻窦炎、肺炎等感染灶的患者中更常见。"
            },
            {
                "q": "脑膜炎的典型三联征是什么？该患者有哪些表现？",
                "a": "发热、头痛、颈强直；该患者三项都有，还有意识障碍",
                "explain": "脑膜炎三联征是发热、头痛、颈强直，但并非所有患者都典型，老年人可能症状不典型，意识障碍更常见。"
            },
            {
                "q": "该患者脑脊液检查最可能出现哪些变化？",
                "a": "外观浑浊或脓性，压力增高，白细胞显著升高（＞1000×10⁶/L，以中性粒细胞为主），蛋白升高，糖降低（＜同期血糖的50%）",
                "explain": "细菌性脑膜炎脑脊液典型改变为化脓性改变：细胞数明显增高、蛋白增高、糖降低。"
            },
            {
                "q": "经验性抗生素治疗应如何选择？为什么？",
                "a": "第三代头孢菌素（头孢曲松或头孢噻肟）+万古霉素，覆盖肺炎链球菌（包括耐药株）和脑膜炎球菌",
                "explain": "由于肺炎链球菌对青霉素耐药率增加，经验性治疗需覆盖耐药菌株，加用万古霉素直到药敏结果回报。"
            },
            {
                "q": "为什么细菌性脑膜炎要使用地塞米松？何时使用最有效？",
                "a": "减轻炎症反应，降低神经系统后遗症和死亡率；应在抗生素使用前或同时使用",
                "explain": "地塞米松可抑制炎症因子释放，减轻脑水肿和神经损伤，但需在抗生素前或同时使用才有效。"
            },
            {
                "q": "肺炎链球菌引起脑膜炎的病理机制是什么？",
                "a": "菌毛黏附于鼻咽部上皮细胞→侵入血流→通过脉络丛进入脑脊液→荚膜抗吞噬→炎症反应导致脑水肿、颅内压增高",
                "explain": "肺炎链球菌先定植于鼻咽部，经血流或直接蔓延（如中耳炎）进入中枢神经系统，荚膜是其重要毒力因子。"
            }
        ]
    },
    
    "侵袭性真菌病_白假丝酵母菌": {
        "case_name": "老年女性念珠菌血症病例",
        "history": """
            患者，吴某，女性，65岁，农民。因"急性胰腺炎"入院治疗，住院第12天出现高热、寒战。患者入院后因胰腺炎禁食，予全胃肠外营养（TPN），留置中心静脉导管。住院第8天曾因腹腔感染使用广谱抗生素（美罗培南）治疗。
            
            既往史：2型糖尿病史8年，血糖控制欠佳（HbA1c 8.5%）。否认高血压、心脏病史。
            
            入院查体：T 39.3℃，P 118次/分，R 24次/分，BP 95/60mmHg。神志清，精神萎靡。口腔黏膜可见散在乳白色斑块，不易拭去。右锁骨下静脉穿刺点无红肿。心肺腹查体未见明显异常。
            
            实验室检查：血常规WBC 15.2×10⁹/L，N 85%，CRP 120mg/L，PCT 2.5ng/mL。血糖15.6mmol/L。
            
            初步诊断：导管相关性血流感染？侵袭性真菌病？
            送检标本：血培养（经外周静脉和导管）、导管尖端培养、口腔拭子真菌培养
        """,
        "quiz_questions": [
            {
                "q": "根据患者的基础病和治疗史，应考虑哪些危险因素？",
                "a": "糖尿病、广谱抗生素使用、中心静脉导管、全胃肠外营养（TPN）、住院时间长",
                "explain": "这些都是侵袭性真菌病的高危因素：广谱抗生素破坏正常菌群，TPN提供真菌营养，导管是真菌定植的门户。"
            },
            {
                "q": "口腔黏膜的乳白色斑块提示什么？与血流感染有关吗？",
                "a": "提示口腔念珠菌病（鹅口疮）；可能是同一菌种，需菌种鉴定确认",
                "explain": "鹅口疮是白假丝酵母菌感染的表现，如果同一菌种入血，可能来自消化道或导管。"
            },
            {
                "q": "白假丝酵母菌的毒力因子有哪些？",
                "a": "黏附素、芽管、分泌性天冬氨酸蛋白酶（SAP）、磷脂酶、菌丝形成等",
                "explain": "白假丝酵母菌的毒力与其形态转换（酵母相→菌丝相）有关，菌丝可侵入组织，分泌的酶可破坏宿主细胞。"
            },
            {
                "q": "如何鉴别念珠菌是定植还是感染？",
                "a": "无菌部位分离（如血培养、组织活检）为感染；有症状、有影像学证据、有危险因素支持感染",
                "explain": "血培养阳性即可诊断念珠菌血症，需要立即抗真菌治疗。痰、尿等非无菌部位培养阳性需结合临床判断。"
            },
            {
                "q": "经验性抗真菌治疗应选择什么药物？为什么？",
                "a": "棘白菌素类（卡泊芬净、米卡芬净），因其广谱、安全、导管相关生物膜活性好",
                "explain": "棘白菌素是念珠菌血症的一线治疗，尤其对氟康唑耐药株有效。氟康唑可用于病情稳定、无耐药风险的敏感菌。"
            },
            {
                "q": "该患者的中心静脉导管应如何处理？",
                "a": "应尽快拔除，因为导管是真菌血症的常见来源，拔除后预后更好",
                "explain": "导管相关性念珠菌血症拔管可缩短菌血症持续时间，降低死亡率。所有导管相关真菌血症都建议拔管。"
            }
        ]
    },
    
    "气性坏疽_产气荚膜梭菌": {
        "case_name": "中年男性创伤后气性坏疽病例",
        "history": """
            患者，周某，男性，45岁，建筑工人。1天前工地上被重物砸伤右下肢，致右小腿开放性骨折，急诊行清创缝合术。术后12小时，患者出现右下肢剧痛，疼痛程度与伤口外观不符，伴烦躁不安、大汗淋漓。
            
            既往史：既往体健，否认高血压、糖尿病史。吸烟史20年。
            
            入院查体：T 39.5℃，P 130次/分，R 28次/分，BP 90/50mmHg。痛苦面容，神志尚清。右小腿明显肿胀，皮肤呈青铜色，张力极高，伤口周围可见暗红色血性渗出，有恶臭。按压伤口周围可闻及捻发音。远端足背动脉搏动减弱。
            
            实验室检查：血常规WBC 25×10⁹/L，N 95%，Hb 120g/L，PLT 80×10⁹/L。CK 2500U/L。创口分泌物涂片可见革兰阳性粗大杆菌。
            
            初步诊断：气性坏疽（产气荚膜梭菌感染）
            送检标本：创口分泌物培养、血培养、组织活检
        """,
        "quiz_questions": [
            {
                "q": "根据患者临床表现，最可能的病原菌是什么？诊断依据是什么？",
                "a": "产气荚膜梭菌；依据：创伤后剧痛、皮肤青铜色、捻发音、全身中毒症状、涂片见革兰阳性粗大杆菌",
                "explain": "气性坏疽是梭菌性肌坏死，产气荚膜梭菌最常见。剧痛是最早症状，气体产生导致捻发音，毒素导致组织坏死和全身中毒。"
            },
            {
                "q": "产气荚膜梭菌的主要毒力因子有哪些？哪个引起特征性表现？",
                "a": "α毒素（卵磷脂酶）、θ毒素、κ毒素、μ毒素等；α毒素引起组织坏死和溶血",
                "explain": "α毒素是卵磷脂酶，可破坏细胞膜，引起组织坏死、溶血、血管通透性增加，是主要致死毒素。气体由细菌发酵糖类产生。"
            },
            {
                "q": "气性坏疽的治疗原则是什么？",
                "a": "紧急手术清创（切开减压、切除坏死组织）、大剂量抗生素（青霉素+克林霉素）、高压氧治疗（辅助）",
                "explain": "清创是治疗核心，必须彻底清除坏死组织，否则毒素继续吸收。抗生素可抑制细菌，但不能清除已坏死组织。"
            },
            {
                "q": "为什么气性坏疽病情进展如此迅速？",
                "a": "细菌在缺氧坏死组织中快速繁殖，产生多种外毒素，破坏周围健康组织，形成恶性循环",
                "explain": "创伤后局部血供障碍、缺氧，利于厌氧菌生长。毒素破坏更多组织，进一步加重缺氧，感染迅速扩散。"
            },
            {
                "q": "该患者是否需要截肢？判断依据是什么？",
                "a": "如果筋膜间隙综合征无法缓解、肌肉广泛坏死、生命体征不稳定，可能需要截肢保命",
                "explain": "气性坏疽可危及生命，当感染无法控制、肢体功能已丧失、毒素持续吸收时，截肢是救命手段。"
            }
        ]
    }
}

# 临床场景库（增强版，包含详细病例）
CLINICAL_SCENARIOS = [
    {
        "name": "社区获得性肺炎",
        "description": "发热、咳嗽、咳痰、胸痛",
        "common_pathogens": ["肺炎链球菌", "金黄色葡萄球菌", "肺炎克雷伯菌"],
        "specimens": ["痰液", "血培养"],
        "detailed_cases": [DETAILED_CASES["社区获得性肺炎_肺炎链球菌"]]
    },
    {
        "name": "尿路感染",
        "description": "尿频、尿急、尿痛、发热",
        "common_pathogens": ["大肠埃希菌", "肺炎克雷伯菌", "奇异变形杆菌"],
        "specimens": ["尿液", "血培养"],
        "detailed_cases": [DETAILED_CASES["尿路感染_大肠埃希菌"]]
    },
    {
        "name": "血流感染",
        "description": "高热、寒战、低血压",
        "common_pathogens": ["金黄色葡萄球菌", "大肠埃希菌", "肺炎克雷伯菌"],
        "specimens": ["血培养"],
        "detailed_cases": [DETAILED_CASES["血流感染_金黄色葡萄球菌"]]
    },
    {
        "name": "导管相关性血流感染",
        "description": "中心静脉导管患者发热、寒战",
        "common_pathogens": ["金黄色葡萄球菌", "表皮葡萄球菌", "白假丝酵母菌"],
        "specimens": ["血培养", "导管尖端"],
        "detailed_cases": [DETAILED_CASES["血流感染_金黄色葡萄球菌"]]
    },
    {
        "name": "结核病",
        "description": "慢性咳嗽、咯血、低热、盗汗、消瘦",
        "common_pathogens": ["结核分枝杆菌"],
        "specimens": ["痰液", "胸水", "脑脊液"],
        "detailed_cases": [DETAILED_CASES["结核病_结核分枝杆菌"]]
    },
    {
        "name": "细菌性脑膜炎",
        "description": "发热、头痛、颈强直",
        "common_pathogens": ["肺炎链球菌", "脑膜炎奈瑟菌", "单核细胞增生李斯特菌"],
        "specimens": ["脑脊液", "血培养"],
        "detailed_cases": [DETAILED_CASES["细菌性脑膜炎_肺炎链球菌"]]
    },
    {
        "name": "侵袭性真菌病",
        "description": "免疫抑制患者、长期抗生素使用后、发热",
        "common_pathogens": ["白假丝酵母菌", "烟曲霉", "新生隐球菌"],
        "specimens": ["血培养", "痰液", "组织活检"],
        "detailed_cases": [DETAILED_CASES["侵袭性真菌病_白假丝酵母菌"]]
    },
    {
        "name": "气性坏疽",
        "description": "创伤后剧痛、肿胀、捻发音",
        "common_pathogens": ["产气荚膜梭菌"],
        "specimens": ["组织", "脓液"],
        "detailed_cases": [DETAILED_CASES["气性坏疽_产气荚膜梭菌"]]
    }
]

# ========== 病原菌知识库（用于药敏等）==========
PATHOGENS_DB = {
    "肺炎链球菌": {
        "name_cn": "肺炎链球菌",
        "gram": "阳性",
        "morphology": "矛头状双球菌，有荚膜",
        "colony": "血平皿α溶血，菌落中央凹陷",
        "biochemistry": "Optochin敏感，胆汁溶菌试验阳性",
        "natural_resistance": ["青霉素G（部分）"],
        "treatment": "青霉素G、头孢曲松、万古霉素"
    },
    "金黄色葡萄球菌": {
        "name_cn": "金黄色葡萄球菌",
        "gram": "阳性",
        "morphology": "葡萄串状排列球菌",
        "colony": "血平皿金黄色菌落，β溶血",
        "biochemistry": "触酶阳性，凝固酶阳性",
        "natural_resistance": ["青霉素G"],
        "treatment": "苯唑西林、万古霉素（MRSA）"
    },
    "大肠埃希菌": {
        "name_cn": "大肠埃希菌",
        "gram": "阴性",
        "morphology": "革兰阴性杆菌",
        "colony": "MAC粉红色菌落",
        "biochemistry": "氧化酶阴性，IMViC：++--",
        "natural_resistance": ["氨苄西林（部分）"],
        "treatment": "头孢菌素类、碳青霉烯类"
    },
    "结核分枝杆菌": {
        "name_cn": "结核分枝杆菌",
        "gram": "阳性（抗酸染色阳性）",
        "morphology": "细长杆菌，抗酸染色红色",
        "colony": "罗氏培养基菜花样菌落",
        "biochemistry": "烟酸试验阳性",
        "natural_resistance": ["多种抗生素天然耐药"],
        "treatment": "异烟肼+利福平+乙胺丁醇+吡嗪酰胺"
    },
    "白假丝酵母菌": {
        "name_cn": "白假丝酵母菌",
        "gram": "阳性（特殊染色）",
        "morphology": "圆形孢子，可见假菌丝",
        "colony": "沙保弱培养基奶油色菌落",
        "biochemistry": "芽管试验阳性",
        "natural_resistance": ["氟康唑（部分）"],
        "treatment": "氟康唑、卡泊芬净、两性霉素B"
    },
    "产气荚膜梭菌": {
        "name_cn": "产气荚膜梭菌",
        "gram": "阳性",
        "morphology": "粗大杆菌，有芽孢",
        "colony": "血平皿双溶血环",
        "biochemistry": "动力阴性，发酵糖类产气",
        "natural_resistance": ["氨基糖苷类"],
        "treatment": "青霉素G+克林霉素"
    }
}

# ========== 案例生成函数（使用详细病例）==========
def generate_case(scenario_name=None, pathogen_name=None):
    """生成新案例"""
    
    # 选择场景
    if scenario_name:
        scenario = next((s for s in CLINICAL_SCENARIOS if s["name"] == scenario_name), None)
    else:
        scenario = random.choice(CLINICAL_SCENARIOS)
    
    # 选择详细病例
    if scenario.get("detailed_cases"):
        detailed_case = random.choice(scenario["detailed_cases"])
    else:
        detailed_case = {
            "case_name": f"{scenario['name']}病例",
            "history": f"这是一个{scenario['name']}的典型病例。{scenario['description']}",
            "quiz_questions": []
        }
    
    # 确定病原体
    if pathogen_name:
        pathogen_key = pathogen_name
    else:
        # 从病例名称中提取病原体
        if "_" in detailed_case.get("case_name", ""):
            parts = detailed_case["case_name"].split("_")
            if len(parts) > 1:
                pathogen_key = parts[1]
            else:
                pathogen_key = scenario["common_pathogens"][0]
        else:
            pathogen_key = scenario["common_pathogens"][0]
    
    pathogen = PATHOGENS_DB.get(pathogen_key, PATHOGENS_DB["肺炎链球菌"])
    
    # 生成患者信息（从病例中提取，或随机生成）
    patients = [
        {"age": 72, "gender": "男", "conditions": ["COPD", "高血压"]},
        {"age": 28, "gender": "女", "conditions": ["健康"]},
        {"age": 35, "gender": "男", "conditions": ["白血病化疗后"]},
        {"age": 68, "gender": "男", "conditions": ["糖尿病", "中耳炎病史"]},
        {"age": 65, "gender": "女", "conditions": ["糖尿病", "胰腺炎"]},
        {"age": 45, "gender": "男", "conditions": ["健康"]}
    ]
    patient = random.choice(patients)
    
    # 生成就诊时间
    admission_date = datetime.now() - timedelta(days=random.randint(1, 10))
    
    # 构建案例
    case = {
        "case_id": f"CASE-{random.randint(1000, 9999)}",
        "case_name": detailed_case["case_name"],
        "scenario": scenario["name"],
        "scenario_desc": scenario["description"],
        "pathogen_key": pathogen_key,
        "pathogen": pathogen,
        "patient": patient,
        "specimens": scenario["specimens"],
        "admission_date": admission_date.strftime("%Y-%m-%d"),
        "generated_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "history": detailed_case["history"],
        "stage_data": {
            "clinical": {
                "chief_complaint": scenario["description"],
                "present_illness": "详见病例描述",
                "vitals": generate_vitals(),
                "physical_exam": generate_physical_exam(scenario["name"]),
                "detailed_history": detailed_case["history"]
            },
            "gram_stain": generate_gram_stain(pathogen, scenario["specimens"][0]),
            "culture": generate_culture_result(pathogen, scenario["specimens"][0]),
            "identification": generate_identification(pathogen),
            "susceptibility": generate_susceptibility(pathogen)
        },
        "quiz_questions": detailed_case.get("quiz_questions", [])
    }
    
    return case

def generate_vitals():
    """生成生命体征"""
    fever = random.uniform(38.0, 40.0)
    return {
        "体温": f"{fever:.1f}℃",
        "脉搏": f"{random.randint(90, 130)}次/分",
        "呼吸": f"{random.randint(20, 30)}次/分",
        "血压": f"{random.randint(90, 150)}/{random.randint(60, 95)}mmHg"
    }

def generate_physical_exam(scenario):
    """生成体格检查"""
    exams = {
        "社区获得性肺炎": "双肺呼吸音粗，可闻及湿啰音",
        "尿路感染": "双肾区叩击痛阳性",
        "血流感染": "皮肤可见瘀点瘀斑",
        "导管相关性血流感染": "导管穿刺点无红肿",
        "结核病": "消瘦体型，呼吸音减弱",
        "细菌性脑膜炎": "颈强直，Kernig征阳性",
        "侵袭性真菌病": "口腔可见白膜覆盖",
        "气性坏疽": "肢体肿胀，皮肤青铜色，有捻发音"
    }
    return exams.get(scenario, "未见明显异常")

def generate_gram_stain(pathogen, specimen):
    """生成涂片结果"""
    return {
        "specimen": specimen,
        "stain_type": "革兰染色",
        "result": f"找到革兰{pathogen['gram']}{pathogen['morphology']}",
        "cells": f"白细胞{random.randint(10,50)}/HP，上皮细胞少量",
        "interpretation": f"符合{pathogen['name_cn']}感染特征"
    }

def generate_culture_result(pathogen, specimen):
    """生成培养结果"""
    growth = "大量" if random.random() > 0.3 else "中等量"
    return {
        "specimen": specimen,
        "medium": "血平皿、MAC平皿、巧克力平皿",
        "growth": f"{growth}生长",
        "colony_morphology": pathogen['colony'],
        "incubation_time": f"{random.randint(18, 48)}小时"
    }

def generate_identification(pathogen):
    """生成鉴定结果"""
    return {
        "method": "质谱仪（MALDI-TOF MS）",
        "result": pathogen['name_cn'],
        "confidence": f"{random.uniform(95, 99.9):.1f}%",
        "biochemical": pathogen['biochemistry']
    }

def generate_susceptibility(pathogen):
    """生成药敏结果"""
    antibiotics = {
        "青霉素G": ["S", "I", "R"],
        "苯唑西林": ["S", "R"],
        "头孢曲松": ["S", "I", "R"],
        "万古霉素": ["S", "R"],
        "利奈唑胺": ["S", "R"],
        "异烟肼": ["S", "R"],
        "利福平": ["S", "R"],
        "氟康唑": ["S", "SDD", "R"],
        "卡泊芬净": ["S", "R"]
    }
    
    results = {}
    # 生成药敏结果（简化版）
    for abx, values in list(antibiotics.items())[:6]:
        if random.random() > 0.3:
            results[abx] = random.choice(values)
    
    return results

# 获取本机IP地址的函数
def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "无法获取IP"

# ========== 页面布局 ==========
# 侧边栏 - 案例生成控制
with st.sidebar:
    st.header("📋 案例生成控制")
    
    # 场景选择
    scenario_options = ["随机生成"] + [s["name"] for s in CLINICAL_SCENARIOS]
    selected_scenario = st.selectbox("选择临床场景", scenario_options)
    
    # 教学模式开关
    st.markdown("---")
    st.subheader("📝 临床教学模式")
    quiz_mode = st.toggle("开启临床问答模式", value=st.session_state.quiz_mode)
    if quiz_mode != st.session_state.quiz_mode:
        st.session_state.quiz_mode = quiz_mode
        st.session_state.show_answer = False
        st.rerun()
    
    if st.session_state.quiz_mode:
        st.info("临床问答模式：请结合病例临床表现和检验结果回答问题")
    
    # 生成按钮
    if st.button("🔄 生成新案例", type="primary", use_container_width=True):
        scenario_name = None if selected_scenario == "随机生成" else selected_scenario
        st.session_state.current_case = generate_case(scenario_name)
        st.session_state.case_stage = 0
        st.session_state.messages = []
        st.session_state.show_answer = False
        st.session_state.user_answer = ""
        st.rerun()
    
    st.markdown("---")
    
    # 案例历史
    st.header("📚 案例历史")
    if st.button("保存当前案例"):
        if st.session_state.current_case:
            st.session_state.case_history.append(st.session_state.current_case)
            st.success("案例已保存")
    
    if st.session_state.case_history:
        for i, case in enumerate(st.session_state.case_history[-5:]):
            st.caption(f"{case['case_id']} - {case['case_name']}")
    
    st.markdown("---")
    
    # 网络访问信息
    st.header("🌐 网络访问")
    local_ip = get_local_ip()
    st.info(f"""
    **本机IP：** {local_ip}
    **端口：** 8501
    
    同网络设备访问：
    `http://{local_ip}:8501`
    """)

# ========== 主界面 ==========
if st.session_state.current_case:
    case = st.session_state.current_case
    
    # 案例头部信息
    st.header(f"📋 {case['case_name']}")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.info(f"**案例ID**\n{case['case_id']}")
    with col2:
        st.info(f"**临床场景**\n{case['scenario']}")
    with col3:
        st.info(f"**病原体**\n{case['pathogen']['name_cn']}")
    
    # 时间轴导航
    st.markdown("---")
    st.subheader("⏳ 检验时间轴")
    
    stages = ["临床资料", "涂片结果", "培养结果", "鉴定结果", "药敏结果"]
    cols = st.columns(len(stages))
    
    for i, stage in enumerate(stages):
        with cols[i]:
            if st.button(stage, key=f"stage_{i}", use_container_width=True,
                        type="primary" if st.session_state.case_stage == i else "secondary"):
                st.session_state.case_stage = i
                st.rerun()
    
    st.markdown("---")
    
    # ========== 分阶段显示 ==========
    current_stage = st.session_state.case_stage
    
    # 阶段0：临床资料
    if current_stage == 0:
        st.header("🏥 详细临床资料")
        
        # 显示详细病史
        st.markdown("### 📝 现病史")
        st.markdown(case['history'])
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("患者基本信息")
            st.write(f"**年龄/性别：** {case['patient']['age']}岁/{case['patient']['gender']}")
            st.write(f"**基础疾病：** {', '.join(case['patient']['conditions'])}")
            st.write(f"**就诊日期：** {case['admission_date']}")
            
            st.subheader("主诉")
            st.write(case['stage_data']['clinical']['chief_complaint'])
        
        with col2:
            st.subheader("生命体征")
            for k, v in case['stage_data']['clinical']['vitals'].items():
                st.write(f"**{k}：** {v}")
            
            st.subheader("体格检查")
            st.write(case['stage_data']['clinical']['physical_exam'])
            
            st.subheader("送检标本")
            st.write(", ".join(case['specimens']))
    
    # 阶段1：涂片结果
    elif current_stage == 1:
        st.header("🔬 涂片结果")
        
        gram = case['stage_data']['gram_stain']
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.subheader("革兰染色结果")
            st.write(f"**标本类型：** {gram['specimen']}")
            st.write(f"**染色方法：** {gram['stain_type']}")
            st.success(f"**镜检所见：** {gram['result']}")
            st.write(f"**细胞学：** {gram['cells']}")
            st.write(f"**初步解读：** {gram['interpretation']}")
        
        with col2:
            st.subheader("临床提示")
            st.info(f"""
            - 疑似菌：{case['pathogen']['name_cn']}
            - 革兰染色：{case['pathogen']['gram']}
            - 形态特征：{case['pathogen']['morphology']}
            """)
    
    # 阶段2：培养结果
    elif current_stage == 2:
        st.header("🧫 培养结果")
        
        culture = case['stage_data']['culture']
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("培养信息")
            st.write(f"**标本：** {culture['specimen']}")
            st.write(f"**培养基：** {culture['medium']}")
            st.write(f"**生长情况：** {culture['growth']}")
            st.write(f"**培养时间：** {culture['incubation_time']}")
        
        with col2:
            st.subheader("菌落形态")
            st.write(culture['colony_morphology'])
            
            st.subheader("菌种特征")
            st.info(f"**典型特征：** {case['pathogen']['colony']}")
    
    # 阶段3：鉴定结果
    elif current_stage == 3:
        st.header("🧪 鉴定结果")
        
        ident = case['stage_data']['identification']
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("鉴定信息")
            st.write(f"**鉴定方法：** {ident['method']}")
            st.success(f"**鉴定结果：** {ident['result']}")
            st.write(f"**置信度：** {ident['confidence']}")
        
        with col2:
            st.subheader("生化反应特征")
            st.write(ident['biochemical'])
            
            st.subheader("临床意义")
            st.info(case['pathogen']['clinical_significance'])
    
    # 阶段4：药敏结果
    elif current_stage == 4:
        st.header("💊 药敏结果")
        
        susc = case['stage_data']['susceptibility']
        
        st.subheader("抗菌药物敏感性")
        
        if susc:
            susc_data = []
            for abx, result in susc.items():
                color = "🟢" if result == "S" else "🟡" if result == "I" else "🔴"
                interpretation = "敏感" if result == "S" else "中介" if result == "I" else "耐药"
                susc_data.append({
                    "抗菌药物": abx,
                    "结果": result,
                    "解释": interpretation,
                    "": color
                })
            
            df = pd.DataFrame(susc_data)
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.warning("暂无药敏结果数据")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("天然耐药提示")
            if case['pathogen'].get('natural_resistance'):
                for drug in case['pathogen']['natural_resistance']:
                    st.warning(f"⚠️ {case['pathogen']['name_cn']} 对 **{drug}** 天然耐药")
            else:
                st.write("无明显天然耐药")
        
        with col2:
            st.subheader("推荐治疗方案")
            st.info(f"**首选治疗：** {case['pathogen']['treatment']}")
    
    # ========== 临床问答模式 ==========
    if st.session_state.quiz_mode and case.get('quiz_questions'):
        st.markdown("---")
        st.header("📝 临床案例分析题")
        st.caption("请结合上述病例的临床表现和检验结果回答问题")
        
        # 题目索引
        if 'current_question_idx' not in st.session_state:
            st.session_state.current_question_idx = 0
        
        questions = case['quiz_questions']
        if questions:
            q_idx = st.session_state.current_question_idx % len(questions)
            q = questions[q_idx]
            
            # 显示题目
            st.subheader(f"问题 {q_idx + 1}: {q['q']}")
            
            # 作答区域
            user_answer = st.text_area("请输入你的诊断/分析/治疗方案:", key="quiz_answer", height=100)
            
            col1, col2, col3 = st.columns([1, 1, 2])
            with col1:
                if st.button("提交答案", use_container_width=True):
                    st.session_state.user_answer = user_answer
                    st.session_state.show_answer = True
            
            with col2:
                if st.button("下一题", use_container_width=True):
                    st.session_state.current_question_idx += 1
                    st.session_state.show_answer = False
                    st.session_state.user_answer = ""
                    st.rerun()
            
            # 显示答案和解析
            if st.session_state.show_answer:
                st.markdown("---")
                st.subheader("📋 答案与解析")
                
                col1, col2 = st.columns(2)
                with col1:
                    st.info(f"**你的答案：**\n{st.session_state.user_answer if st.session_state.user_answer else '未作答'}")
                with col2:
                    st.success(f"**参考答案：**\n{q['a']}")
                
                st.markdown("**🔍 解析：**")
                st.markdown(q.get('explain', '无解析'))
                
                # 简单判断
                if st.session_state.user_answer and q['a'].lower() in st.session_state.user_answer.lower():
                    st.success("✅ 答案方向正确！")
                elif st.session_state.user_answer:
                    st.warning("⚠️ 答案与参考不一致，请结合解析重新思考")
    
    # ========== AI 对话助手 ==========
    st.markdown("---")
    st.header("💬 临床思维助教")
    
    # 显示历史消息
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # 输入框
    if prompt := st.chat_input("请输入临床问题（如：为什么选择这个抗生素？下一步还需要什么检查？）"):
        # 添加用户消息
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # 生成AI回复
        with st.chat_message("assistant"):
            # 构建上下文
            case_info = f"""
            当前案例：{case['case_name']}
            病原体：{case['pathogen']['name_cn']}
            当前阶段：{stages[current_stage]}
            """
            
            # 简单的规则回复
            if "什么病" in prompt or "诊断" in prompt:
                response = f"根据临床表现和检验结果，诊断为 **{case['pathogen']['name_cn']}** 感染。{case['pathogen'].get('clinical_significance', '')}"
            elif "为什么" in prompt:
                response = f"这是因为{case['pathogen']['name_cn']}的临床特点：{case['pathogen'].get('clinical_significance', '请结合病例分析')}"
            elif "下一步" in prompt:
                next_stage_idx = min(current_stage + 1, 4)
                response = f"建议等待 **{stages[next_stage_idx]}** 结果，同时监测患者生命体征，对症支持治疗。"
            elif "治疗" in prompt or "抗生素" in prompt:
                response = f"治疗方案可考虑：{case['pathogen']['treatment']}。需结合药敏结果调整。"
            else:
                response = f"您想了解关于{case['pathogen']['name_cn']}感染的哪个方面？\n- 病原学特点\n- 临床表现\n- 诊断依据\n- 治疗方案"
            
            st.markdown(response)
            st.session_state.messages.append({"role": "assistant", "content": response})

else:
    # 初始状态
    st.info("👈 请在侧边栏点击「生成新案例」开始临床案例学习")
    
    # 功能介绍
    st.markdown("""
    ## 🎯 临床微生物检验教学系统
    
    本系统专为临床微生物检验教学设计的智能案例生成工具，具有以下特点：
    
    ### 🔬 真实临床案例
    - 完整的现病史、既往史、体格检查
    - 结合临床表现和检验结果分析
    - 涵盖常见感染性疾病
    
    ### 📝 临床思维训练
    - 每例配有多道临床案例分析题
    - 问题涉及诊断、鉴别诊断、治疗
    - 提供详细答案和解析
    
    ### ⏳ 检验时间轴推演
    - 分阶段展示检验结果
    - 模拟真实检验流程
    - 培养阶段性判断能力
    
    ### 💊 药敏与治疗
    - 天然耐药特性提示
    - 推荐治疗方案
    - 结合临床实际
    
    ### 💬 临床思维助教
    - 随时提问获得解答
    - 结合当前案例指导
    - 培养临床决策能力
    
    ### 使用方式：
    1. 在侧边栏选择临床场景
    2. 点击「生成新案例」
    3. 按时间轴逐步查看检验结果
    4. 开启「临床问答模式」进行案例题练习
    5. 在对话框提问获取临床指导
    """)

# 底部
st.markdown("---")
col1, col2 = st.columns(2)
with col1:
    st.caption("🦠 临床微生物检验智能教学系统 v3.0 | 基于真实临床案例设计")
with col2:
    st.caption(f"📡 局域网访问: http://{get_local_ip()}:8501")

# 侧边栏底部提示
st.sidebar.markdown("---")
st.sidebar.caption("💡 临床提示：问答模式中的问题都基于当前病例，请仔细阅读临床资料")
