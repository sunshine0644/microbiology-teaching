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
st.title("🦠 微生物检验智能案例系统 - 教学版")
st.markdown("---")

# ========== 扩增的知识库 ==========
# 病原菌知识库（增加到20种）
PATHOGENS_DB = {
    # 革兰阳性球菌
    "Staphylococcus aureus": {
        "name_cn": "金黄色葡萄球菌",
        "gram": "阳性",
        "morphology": "葡萄串状排列的革兰阳性球菌",
        "colony": "血平皿上形成金黄色或白色菌落，周围有透明溶血环（β溶血）",
        "biochemistry": "触酶阳性，凝固酶阳性，甘露醇发酵阳性",
        "natural_resistance": ["青霉素G"],
        "common_specimens": ["脓液", "伤口拭子", "痰液", "血培养", "骨髓"],
        "clinical_significance": "可引起皮肤软组织感染、肺炎、骨髓炎、败血症、中毒性休克综合征等",
        "treatment": "耐酶青霉素（如苯唑西林）、万古霉素（用于MRSA）",
        "quiz_questions": [
            {"q": "金黄色葡萄球菌在血平皿上的溶血类型是？", "a": "β溶血（完全溶血）"},
            {"q": "鉴别金黄色葡萄球菌与其他葡萄球菌的关键生化试验是？", "a": "凝固酶试验"},
            {"q": "MRSA指的是什么？", "a": "耐甲氧西林金黄色葡萄球菌"}
        ]
    },
    "Staphylococcus epidermidis": {
        "name_cn": "表皮葡萄球菌",
        "gram": "阳性",
        "morphology": "葡萄串状排列的革兰阳性球菌",
        "colony": "血平皿上形成白色菌落，通常无溶血或γ溶血",
        "biochemistry": "触酶阳性，凝固酶阴性，对新生霉素敏感",
        "natural_resistance": ["青霉素G", "苯唑西林（部分）"],
        "common_specimens": ["血培养（导管相关）", "植入物周围", "尿液"],
        "clinical_significance": "条件致病菌，主要引起导管相关感染、植入物感染、免疫抑制患者感染",
        "treatment": "万古霉素、利奈唑胺",
        "quiz_questions": [
            {"q": "表皮葡萄球菌的主要致病特点是什么？", "a": "产生黏液，易于黏附在医用植入物表面"},
            {"q": "表皮葡萄球菌的凝固酶试验结果？", "a": "阴性"},
            {"q": "表皮葡萄球菌最常见的感染类型？", "a": "导管相关血流感染"}
        ]
    },
    "Streptococcus pyogenes": {
        "name_cn": "化脓性链球菌",
        "gram": "阳性",
        "morphology": "链状排列的革兰阳性球菌",
        "colony": "血平皿上形成灰白色菌落，周围有宽大透明溶血环（β溶血）",
        "biochemistry": "杆菌肽敏感，PYR试验阳性",
        "natural_resistance": ["无特殊天然耐药"],
        "common_specimens": ["咽拭子", "脓液", "血培养"],
        "clinical_significance": "引起化脓性感染（咽炎、脓疱疮）、毒素性疾病（猩红热）、免疫性疾病（风湿热、肾小球肾炎）",
        "treatment": "青霉素G为首选，红霉素、克林霉素",
        "quiz_questions": [
            {"q": "化脓性链球菌的溶血类型？", "a": "β溶血"},
            {"q": "化脓性链球菌可引起的免疫后遗症有哪些？", "a": "风湿热和急性肾小球肾炎"},
            {"q": "鉴别化脓性链球菌的简单试验？", "a": "杆菌肽敏感试验"}
        ]
    },
    "Streptococcus agalactiae": {
        "name_cn": "无乳链球菌",
        "gram": "阳性",
        "morphology": "链状排列的革兰阳性球菌",
        "colony": "血平皿上形成灰白色菌落，周围有窄透明溶血环（β溶血）",
        "biochemistry": "CAMP试验阳性，马尿酸钠水解阳性",
        "natural_resistance": ["无特殊天然耐药"],
        "common_specimens": ["阴道拭子", "尿液", "血培养（新生儿）", "脑脊液"],
        "clinical_significance": "新生儿感染（败血症、脑膜炎）、孕妇生殖道感染、免疫功能低下者感染",
        "treatment": "青霉素G、氨苄西林",
        "quiz_questions": [
            {"q": "无乳链球菌是哪个年龄段人群的重要病原菌？", "a": "新生儿"},
            {"q": "CAMP试验用于鉴别哪种链球菌？", "a": "无乳链球菌"},
            {"q": "孕妇筛查GBS的目的是？", "a": "预防新生儿早发感染"}
        ]
    },
    "Streptococcus pneumoniae": {
        "name_cn": "肺炎链球菌",
        "gram": "阳性",
        "morphology": "矛头状双球菌，呈钝端相对，有荚膜",
        "colony": "血平皿上形成灰色扁平菌落，周围有草绿色溶血环（α溶血），培养48h后菌落中央凹陷呈脐窝状",
        "biochemistry": "Optochin敏感，胆汁溶菌试验阳性，菊糖发酵阳性",
        "natural_resistance": ["青霉素G（耐药株增多）"],
        "common_specimens": ["痰液", "血培养", "脑脊液", "脓液"],
        "clinical_significance": "社区获得性肺炎最常见病原体，可引起肺炎、脑膜炎、中耳炎、鼻窦炎",
        "treatment": "青霉素G、头孢曲松、万古霉素（耐药株）",
        "quiz_questions": [
            {"q": "肺炎链球菌的溶血类型？", "a": "α溶血（草绿色溶血）"},
            {"q": "鉴别肺炎链球菌的两种重要试验？", "a": "Optochin敏感试验和胆汁溶菌试验"},
            {"q": "肺炎链球菌的荚膜有什么意义？", "a": "抗吞噬，是主要毒力因子"}
        ]
    },
    "Enterococcus faecalis": {
        "name_cn": "粪肠球菌",
        "gram": "阳性",
        "morphology": "链状排列的革兰阳性球菌",
        "colony": "血平皿上形成灰白色菌落，α/γ溶血",
        "biochemistry": "6.5% NaCl生长，胆汁七叶苷阳性，PYR阳性",
        "natural_resistance": ["多种抗生素固有耐药", "头孢菌素类", "克林霉素"],
        "common_specimens": ["尿液", "腹水", "血培养", "胆汁"],
        "clinical_significance": "尿路感染、腹腔感染、心内膜炎、医院感染",
        "treatment": "氨苄西林+庆大霉素、万古霉素（注意VRE）、利奈唑胺",
        "quiz_questions": [
            {"q": "肠球菌对哪些抗生素固有耐药？", "a": "头孢菌素类、克林霉素"},
            {"q": "VRE指的是什么？", "a": "耐万古霉素肠球菌"},
            {"q": "肠球菌在6.5% NaCl培养基上能否生长？", "a": "能生长"}
        ]
    },
    
    # 革兰阴性杆菌 - 肠杆菌科
    "Escherichia coli": {
        "name_cn": "大肠埃希菌",
        "gram": "阴性",
        "morphology": "革兰阴性杆菌",
        "colony": "MAC平皿上形成粉红色菌落（乳糖发酵），血平皿上灰色菌落",
        "biochemistry": "氧化酶阴性，IMViC：++--，吲哚阳性，MR阳性",
        "natural_resistance": ["氨苄西林（部分）、阿莫西林"],
        "common_specimens": ["尿液", "粪便", "脓液", "腹水", "血培养"],
        "clinical_significance": "尿路感染最常见病原体，可引起腹腔感染、败血症、新生儿脑膜炎",
        "treatment": "头孢菌素类、碳青霉烯类（产ESBL者）、氨基糖苷类",
        "quiz_questions": [
            {"q": "大肠埃希菌在MAC培养基上的菌落颜色？", "a": "粉红色（乳糖发酵）"},
            {"q": "大肠埃希菌的IMViC结果？", "a": "++--（吲哚+、MR+、VP-、枸橼酸盐-）"},
            {"q": "产ESBL的大肠埃希菌对哪类抗生素耐药？", "a": "头孢菌素类"}
        ]
    },
    "Klebsiella pneumoniae": {
        "name_cn": "肺炎克雷伯菌",
        "gram": "阴性",
        "morphology": "革兰阴性杆菌，有荚膜",
        "colony": "MAC平皿上形成粉红色、黏液型菌落（乳糖发酵），拉丝试验阳性",
        "biochemistry": "氧化酶阴性，吲哚阴性，MR阴性，VP阳性，枸橼酸盐阳性，脲酶阳性",
        "natural_resistance": ["氨苄西林", "阿莫西林"],
        "common_specimens": ["痰液", "尿液", "血培养", "脓液"],
        "clinical_significance": "医院感染常见病原菌，引起肺炎、尿路感染、败血症、肝脓肿",
        "treatment": "头孢菌素类、碳青霉烯类（注意CRE）、氨基糖苷类",
        "quiz_questions": [
            {"q": "肺炎克雷伯菌的菌落特征？", "a": "黏液型菌落，拉丝试验阳性"},
            {"q": "肺炎克雷伯菌对哪种抗生素天然耐药？", "a": "氨苄西林"},
            {"q": "CRE指的是什么？", "a": "耐碳青霉烯类肠杆菌科细菌"}
        ]
    },
    "Proteus mirabilis": {
        "name_cn": "奇异变形杆菌",
        "gram": "阴性",
        "morphology": "革兰阴性杆菌，多形性",
        "colony": "血平皿上呈迁徙生长现象（薄膜状），MAC平皿上无色透明（不发酵乳糖）",
        "biochemistry": "氧化酶阴性，苯丙氨酸脱氨酶阳性，脲酶阳性，硫化氢阳性",
        "natural_resistance": ["四环素", "多粘菌素"],
        "common_specimens": ["尿液", "伤口", "脓液", "耳分泌物"],
        "clinical_significance": "尿路感染（尤其与结石相关）、伤口感染、医院感染",
        "treatment": "氨苄西林、头孢菌素类、喹诺酮类",
        "quiz_questions": [
            {"q": "奇异变形杆菌在血平皿上的特征性生长现象？", "a": "迁徙生长"},
            {"q": "奇异变形杆菌的脲酶试验结果？", "a": "阳性，与尿路结石形成有关"},
            {"q": "变形杆菌属能否发酵乳糖？", "a": "不能"}
        ]
    },
    "Salmonella typhi": {
        "name_cn": "伤寒沙门菌",
        "gram": "阴性",
        "morphology": "革兰阴性杆菌",
        "colony": "MAC平皿上无色透明（不发酵乳糖），SS平皿上黑色中心",
        "biochemistry": "氧化酶阴性，发酵葡萄糖产酸产气，H2S阳性，赖氨酸脱羧酶阳性",
        "natural_resistance": ["无特殊天然耐药"],
        "common_specimens": ["血培养（第1周）", "粪便培养（第2-3周）", "骨髓培养", "尿液"],
        "clinical_significance": "引起伤寒，表现为持续高热、相对缓脉、玫瑰疹、肝脾肿大",
        "treatment": "头孢曲松、阿奇霉素、氟喹诺酮类",
        "quiz_questions": [
            {"q": "伤寒沙门菌在MAC培养基上的菌落颜色？", "a": "无色透明（不发酵乳糖）"},
            {"q": "伤寒病程中哪周采集血培养阳性率最高？", "a": "第1周"},
            {"q": "肥达反应检测的是什么？", "a": "伤寒沙门菌的抗体"}
        ]
    },
    "Shigella dysenteriae": {
        "name_cn": "痢疾志贺菌",
        "gram": "阴性",
        "morphology": "革兰阴性杆菌",
        "colony": "MAC平皿上无色透明（不发酵乳糖），SS平皿上透明菌落",
        "biochemistry": "氧化酶阴性，发酵葡萄糖不产气，不发酵乳糖，不产生H2S，无动力",
        "natural_resistance": ["多种抗生素耐药常见"],
        "common_specimens": ["粪便", "肛拭子"],
        "clinical_significance": "引起细菌性痢疾，表现为腹痛、腹泻、里急后重、脓血便",
        "treatment": "根据药敏结果选择，阿奇霉素、头孢曲松、环丙沙星",
        "quiz_questions": [
            {"q": "志贺菌有无鞭毛？", "a": "无鞭毛，无动力"},
            {"q": "志贺菌引起的典型临床表现？", "a": "腹痛、腹泻、里急后重、脓血便"},
            {"q": "志贺菌能否发酵乳糖？", "a": "不能"}
        ]
    },
    
    # 革兰阴性杆菌 - 非发酵菌
    "Pseudomonas aeruginosa": {
        "name_cn": "铜绿假单胞菌",
        "gram": "阴性",
        "morphology": "革兰阴性杆菌",
        "colony": "血平皿上形成扁平菌落，有金属光泽、生姜味、β溶血，产生绿脓素呈蓝绿色",
        "biochemistry": "氧化酶阳性，分解葡萄糖，不分解乳糖，动力阳性",
        "natural_resistance": ["多种抗生素天然耐药", "氨苄西林", "阿莫西林", "头孢噻肟", "四环素"],
        "common_specimens": ["痰液（尤其ICU患者）", "烧伤创面", "尿液", "脓液"],
        "clinical_significance": "条件致病菌，引起ICU获得性肺炎、烧伤创面感染、尿路感染、败血症",
        "treatment": "抗假单胞菌青霉素（哌拉西林）、头孢他啶、碳青霉烯类、环丙沙星、氨基糖苷类",
        "quiz_questions": [
            {"q": "铜绿假单胞菌的特征性色素？", "a": "绿脓素（蓝绿色）"},
            {"q": "铜绿假单胞菌的特征性气味？", "a": "生姜味"},
            {"q": "铜绿假单胞菌对哪些抗生素天然耐药？", "a": "氨苄西林、阿莫西林、头孢噻肟、四环素等"}
        ]
    },
    "Acinetobacter baumannii": {
        "name_cn": "鲍曼不动杆菌",
        "gram": "阴性",
        "morphology": "革兰阴性球杆菌，双球状排列",
        "colony": "血平皿上形成灰白色、光滑菌落，无溶血",
        "biochemistry": "氧化酶阴性，动力阴性，葡萄糖氧化",
        "natural_resistance": ["多种抗生素固有耐药"],
        "common_specimens": ["痰液", "血培养", "伤口拭子", "尿液"],
        "clinical_significance": "医院感染重要病原菌，引起VAP、血流感染、创面感染，多重耐药常见",
        "treatment": "舒巴坦制剂、碳青霉烯类、替加环素、多粘菌素",
        "quiz_questions": [
            {"q": "鲍曼不动杆菌的动力特点？", "a": "无动力"},
            {"q": "鲍曼不动杆菌的氧化酶试验结果？", "a": "阴性"},
            {"q": "鲍曼不动杆菌常见的感染类型？", "a": "呼吸机相关性肺炎（VAP）"}
        ]
    },
    "Stenotrophomonas maltophilia": {
        "name_cn": "嗜麦芽窄食单胞菌",
        "gram": "阴性",
        "morphology": "革兰阴性杆菌",
        "colony": "血平皿上形成淡绿色、氨味菌落",
        "biochemistry": "氧化酶阴性（弱阳性），动力阳性，氧化葡萄糖、麦芽糖",
        "natural_resistance": ["碳青霉烯类", "氨基糖苷类", "多种β-内酰胺类"],
        "common_specimens": ["痰液", "血培养", "导管尖端"],
        "clinical_significance": "医院感染条件致病菌，引起免疫抑制患者肺炎、菌血症",
        "treatment": "复方新诺明为首选，替卡西林/克拉维酸、左氧氟沙星",
        "quiz_questions": [
            {"q": "嗜麦芽窄食单胞菌对哪类抗生素天然耐药？", "a": "碳青霉烯类"},
            {"q": "嗜麦芽窄食单胞菌的首选治疗药物？", "a": "复方新诺明"},
            {"q": "嗜麦芽窄食单胞菌的氧化酶试验结果？", "a": "阴性或弱阳性"}
        ]
    },
    
    # 弧菌
    "Vibrio cholerae": {
        "name_cn": "霍乱弧菌",
        "gram": "阴性",
        "morphology": "革兰阴性弧菌，逗点状",
        "colony": "TCBS平皿上形成黄色菌落",
        "biochemistry": "氧化酶阳性，动力阳性（穿梭样），发酵蔗糖",
        "natural_resistance": ["多种抗生素耐药性增加"],
        "common_specimens": ["粪便", "呕吐物"],
        "clinical_significance": "引起霍乱，表现为大量水样便（米泔水样）、严重脱水、电解质紊乱",
        "treatment": "补液为主，多西环素、阿奇霉素",
        "quiz_questions": [
            {"q": "霍乱弧菌的动力特点？", "a": "穿梭样运动"},
            {"q": "霍乱弧菌在TCBS培养基上的菌落颜色？", "a": "黄色"},
            {"q": "霍乱的特征性粪便外观？", "a": "米泔水样便"}
        ]
    },
    
    # 革兰阳性杆菌
    "Bacillus anthracis": {
        "name_cn": "炭疽芽孢杆菌",
        "gram": "阳性",
        "morphology": "革兰阳性大杆菌，竹节状排列，有芽孢",
        "colony": "血平皿上形成灰白色、毛玻璃样菌落，无溶血或弱溶血",
        "biochemistry": "触酶阳性，动力阴性，串珠试验阳性",
        "natural_resistance": ["无特殊"],
        "common_specimens": ["皮肤病灶", "痰液", "血培养"],
        "clinical_significance": "引起炭疽病（皮肤炭疽、吸入性炭疽、肠炭疽），生物恐怖病原体",
        "treatment": "青霉素G、环丙沙星、多西环素",
        "quiz_questions": [
            {"q": "炭疽芽孢杆菌的形态特征？", "a": "竹节状排列的革兰阳性大杆菌"},
            {"q": "炭疽芽孢杆菌有无动力？", "a": "无动力"},
            {"q": "炭疽病的三种临床类型？", "a": "皮肤炭疽、吸入性炭疽、肠炭疽"}
        ]
    },
    "Listeria monocytogenes": {
        "name_cn": "单核细胞增生李斯特菌",
        "gram": "阳性",
        "morphology": "革兰阳性短杆菌",
        "colony": "血平皿上形成窄β溶血环",
        "biochemistry": "触酶阳性，CAMP试验阳性，动力阳性（室温），水解七叶苷",
        "natural_resistance": ["头孢菌素类天然耐药"],
        "common_specimens": ["血培养", "脑脊液", "新生儿标本", "食物"],
        "clinical_significance": "引起新生儿感染、孕妇感染、免疫功能低下者脑膜炎",
        "treatment": "氨苄西林+庆大霉素，复方新诺明",
        "quiz_questions": [
            {"q": "李斯特菌对哪类抗生素天然耐药？", "a": "头孢菌素类"},
            {"q": "李斯特菌在室温下的动力特点？", "a": "阳性，呈伞状生长"},
            {"q": "李斯特菌主要感染人群？", "a": "新生儿、孕妇、老年人、免疫低下者"}
        ]
    },
    
    # 分枝杆菌
    "Mycobacterium tuberculosis": {
        "name_cn": "结核分枝杆菌",
        "gram": "阳性（抗酸染色阳性）",
        "morphology": "细长微弯的杆菌，抗酸染色呈红色",
        "colony": "罗氏培养基上生长缓慢（2-8周），呈菜花样、粗糙型菌落",
        "biochemistry": "烟酸试验阳性，硝酸盐还原阳性",
        "natural_resistance": ["多种抗生素天然耐药"],
        "common_specimens": ["痰液", "脑脊液", "胸水", "尿", "组织活检"],
        "clinical_significance": "引起肺结核、结核性脑膜炎、肾结核等，是重要传染病",
        "treatment": "异烟肼+利福平+乙胺丁醇+吡嗪酰胺（四联方案）",
        "quiz_questions": [
            {"q": "结核分枝杆菌的染色方法？", "a": "抗酸染色"},
            {"q": "结核分枝杆菌的生长特点？", "a": "生长缓慢（2-8周）"},
            {"q": "结核病的一线治疗方案？", "a": "异烟肼+利福平+乙胺丁醇+吡嗪酰胺"}
        ]
    },
    "Mycobacterium leprae": {
        "name_cn": "麻风分枝杆菌",
        "gram": "阳性（抗酸染色阳性）",
        "morphology": "短小杆菌，常呈束状排列",
        "colony": "体外不能培养",
        "biochemistry": "不适用",
        "natural_resistance": ["无体外培养数据"],
        "common_specimens": ["皮肤活检", "鼻黏膜刮片"],
        "clinical_significance": "引起麻风病，侵犯皮肤、周围神经",
        "treatment": "氨苯砜+利福平+氯法齐明（联合化疗）",
        "quiz_questions": [
            {"q": "麻风分枝杆菌能否体外培养？", "a": "不能"},
            {"q": "麻风病主要侵犯哪些组织？", "a": "皮肤和周围神经"},
            {"q": "麻风病的联合化疗药物？", "a": "氨苯砜、利福平、氯法齐明"}
        ]
    },
    
    # 厌氧菌
    "Clostridium perfringens": {
        "name_cn": "产气荚膜梭菌",
        "gram": "阳性",
        "morphology": "革兰阳性粗大杆菌，有芽孢",
        "colony": "血平皿上形成双溶血环，卵黄平皿上Nagler反应阳性",
        "biochemistry": "发酵多种糖类，产气，动力阴性",
        "natural_resistance": ["氨基糖苷类"],
        "common_specimens": ["伤口分泌物", "组织", "血培养"],
        "clinical_significance": "引起气性坏疽、食物中毒、坏死性肠炎",
        "treatment": "青霉素G、克林霉素、清创手术",
        "quiz_questions": [
            {"q": "产气荚膜梭菌的特征性溶血现象？", "a": "双溶血环"},
            {"q": "产气荚膜梭菌引起的典型疾病？", "a": "气性坏疽"},
            {"q": "Nagler试验检测的是什么毒素？", "a": "α毒素（卵磷脂酶）"}
        ]
    },
    "Bacteroides fragilis": {
        "name_cn": "脆弱拟杆菌",
        "gram": "阴性",
        "morphology": "革兰阴性杆菌，两端钝圆",
        "colony": "血平皿上形成灰白色菌落，厌氧生长",
        "biochemistry": "发酵葡萄糖，水解七叶苷，耐胆汁",
        "natural_resistance": ["青霉素G", "头孢菌素类（部分）"],
        "common_specimens": ["腹腔脓液", "血培养", "盆腔标本"],
        "clinical_significance": "腹腔感染最常见的厌氧菌，引起腹腔脓肿、败血症",
        "treatment": "甲硝唑、碳青霉烯类、β-内酰胺酶抑制剂复合制剂",
        "quiz_questions": [
            {"q": "脆弱拟杆菌的感染部位常见于？", "a": "腹腔感染"},
            {"q": "脆弱拟杆菌对甲硝唑的敏感性？", "a": "敏感"},
            {"q": "脆弱拟杆菌能否在20%胆汁中生长？", "a": "能生长（耐胆汁）"}
        ]
    },
    
    # 真菌
    "Candida albicans": {
        "name_cn": "白假丝酵母菌",
        "gram": "阳性（但通常用特殊染色）",
        "morphology": "圆形或卵圆形芽生孢子，可见假菌丝",
        "colony": "沙保弱培养基上形成奶油色、光滑菌落，有酵母味",
        "biochemistry": "芽管试验阳性，厚膜孢子形成",
        "natural_resistance": ["氟康唑（部分耐药）"],
        "common_specimens": ["痰液", "尿液", "阴道分泌物", "口腔拭子", "血培养"],
        "clinical_significance": "条件致病菌，引起鹅口疮、阴道炎、尿路感染、侵袭性念珠菌病",
        "treatment": "氟康唑、卡泊芬净、两性霉素B",
        "quiz_questions": [
            {"q": "白假丝酵母菌的芽管试验结果？", "a": "阳性"},
            {"q": "白假丝酵母菌在玉米粉培养基上形成什么结构？", "a": "厚膜孢子"},
            {"q": "念珠菌感染的常见危险因素？", "a": "免疫抑制、广谱抗生素使用、糖尿病"}
        ]
    },
    "Cryptococcus neoformans": {
        "name_cn": "新生隐球菌",
        "gram": "阳性（但用墨汁染色）",
        "morphology": "圆形酵母样细胞，有宽大荚膜",
        "colony": "沙保弱培养基上形成黏液型、奶油色菌落",
        "biochemistry": "脲酶阳性，不发酵糖类",
        "natural_resistance": ["棘白菌素类"],
        "common_specimens": ["脑脊液", "痰液", "血培养"],
        "clinical_significance": "引起隐球菌性脑膜炎（尤其HIV患者）、肺隐球菌病",
        "treatment": "两性霉素B+氟胞嘧啶诱导，氟康唑巩固",
        "quiz_questions": [
            {"q": "新生隐球菌的荚膜用什么方法观察？", "a": "墨汁染色"},
            {"q": "新生隐球菌的脲酶试验结果？", "a": "阳性"},
            {"q": "隐球菌性脑膜炎常见于哪类人群？", "a": "HIV/AIDS患者"}
        ]
    },
    "Aspergillus fumigatus": {
        "name_cn": "烟曲霉",
        "gram": "不适用（真菌）",
        "morphology": "分隔菌丝，45°分支，分生孢子头",
        "colony": "沙保弱培养基上形成绿色或灰绿色绒毛状菌落",
        "biochemistry": "不适用",
        "natural_resistance": ["氟康唑（天然耐药）"],
        "common_specimens": ["痰液", "支气管肺泡灌洗液", "组织活检"],
        "clinical_significance": "引起肺曲霉病（过敏性、曲霉球、侵袭性）、鼻窦曲霉病",
        "treatment": "伏立康唑为首选，两性霉素B、卡泊芬净",
        "quiz_questions": [
            {"q": "烟曲霉对哪种唑类药物天然耐药？", "a": "氟康唑"},
            {"q": "侵袭性曲霉病的首选治疗药物？", "a": "伏立康唑"},
            {"q": "曲霉菌的镜下形态特征？", "a": "分隔菌丝，45°分支"}
        ]
    }
}

# 临床场景库（增加到15种）
CLINICAL_SCENARIOS = [
    # 呼吸道感染
    {
        "name": "社区获得性肺炎",
        "description": "发热、咳嗽、咳痰、胸痛",
        "common_pathogens": ["Streptococcus pneumoniae", "Staphylococcus aureus", "Haemophilus influenzae", "Klebsiella pneumoniae"],
        "specimens": ["痰液", "血培养"]
    },
    {
        "name": "医院获得性肺炎",
        "description": "住院48小时后发热、咳嗽、脓痰",
        "common_pathogens": ["Pseudomonas aeruginosa", "Staphylococcus aureus", "Klebsiella pneumoniae", "Acinetobacter baumannii"],
        "specimens": ["痰液", "血培养", "BALF"]
    },
    {
        "name": "呼吸机相关性肺炎",
        "description": "机械通气患者发热、脓性分泌物、氧合下降",
        "common_pathogens": ["Pseudomonas aeruginosa", "Acinetobacter baumannii", "Staphylococcus aureus", "Stenotrophomonas maltophilia"],
        "specimens": ["气管吸取物", "BALF", "血培养"]
    },
    
    # 尿路感染
    {
        "name": "单纯性尿路感染",
        "description": "尿频、尿急、尿痛",
        "common_pathogens": ["Escherichia coli", "Staphylococcus saprophyticus", "Klebsiella pneumoniae"],
        "specimens": ["尿液"]
    },
    {
        "name": "复杂性尿路感染",
        "description": "发热、腰痛、有导管或结石",
        "common_pathogens": ["Escherichia coli", "Klebsiella pneumoniae", "Pseudomonas aeruginosa", "Enterococcus faecalis", "Proteus mirabilis"],
        "specimens": ["尿液", "血培养"]
    },
    
    # 血流感染
    {
        "name": "原发性血流感染",
        "description": "高热、寒战、低血压",
        "common_pathogens": ["Escherichia coli", "Staphylococcus aureus", "Klebsiella pneumoniae", "Pseudomonas aeruginosa"],
        "specimens": ["血培养"]
    },
    {
        "name": "导管相关性血流感染",
        "description": "中心静脉导管患者发热、寒战",
        "common_pathogens": ["Staphylococcus epidermidis", "Staphylococcus aureus", "Candida albicans", "Pseudomonas aeruginosa"],
        "specimens": ["血培养", "导管尖端"]
    },
    
    # 腹腔感染
    {
        "name": "腹腔感染",
        "description": "腹痛、发热、腹膜炎体征",
        "common_pathogens": ["Escherichia coli", "Bacteroides fragilis", "Klebsiella pneumoniae", "Enterococcus faecalis"],
        "specimens": ["腹水", "脓液", "血培养"]
    },
    
    # 中枢神经系统感染
    {
        "name": "细菌性脑膜炎",
        "description": "发热、头痛、颈强直",
        "common_pathogens": ["Streptococcus pneumoniae", "Neisseria meningitidis", "Listeria monocytogenes", "Escherichia coli"],
        "specimens": ["脑脊液", "血培养"]
    },
    
    # 皮肤软组织感染
    {
        "name": "皮肤软组织感染",
        "description": "局部红肿热痛、化脓",
        "common_pathogens": ["Staphylococcus aureus", "Streptococcus pyogenes"],
        "specimens": ["脓液", "伤口拭子"]
    },
    {
        "name": "糖尿病足感染",
        "description": "糖尿病患者足部溃疡、红肿、坏死",
        "common_pathogens": ["Staphylococcus aureus", "Pseudomonas aeruginosa", "Escherichia coli", "Bacteroides fragilis"],
        "specimens": ["深部组织", "脓液"]
    },
    {
        "name": "气性坏疽",
        "description": "创伤后剧痛、肿胀、捻发音",
        "common_pathogens": ["Clostridium perfringens"],
        "specimens": ["组织", "脓液"]
    },
    
    # 特殊感染
    {
        "name": "结核病",
        "description": "慢性咳嗽、咯血、低热、盗汗、消瘦",
        "common_pathogens": ["Mycobacterium tuberculosis"],
        "specimens": ["痰液", "胸水", "脑脊液"]
    },
    {
        "name": "侵袭性真菌病",
        "description": "免疫抑制患者、长期抗生素使用后、发热",
        "common_pathogens": ["Candida albicans", "Aspergillus fumigatus", "Cryptococcus neoformans"],
        "specimens": ["血培养", "痰液", "组织活检"]
    },
    {
        "name": "感染性腹泻",
        "description": "腹泻、腹痛、发热",
        "common_pathogens": ["Escherichia coli", "Salmonella typhi", "Shigella dysenteriae", "Vibrio cholerae"],
        "specimens": ["粪便"]
    }
]

# ========== 案例生成函数 ==========
def generate_case(scenario_name=None, pathogen_name=None):
    """生成新案例"""
    
    # 选择场景
    if scenario_name:
        scenario = next((s for s in CLINICAL_SCENARIOS if s["name"] == scenario_name), None)
    else:
        scenario = random.choice(CLINICAL_SCENARIOS)
    
    # 选择病原体
    if pathogen_name:
        pathogen_key = pathogen_name
        pathogen = PATHOGENS_DB[pathogen_key]
    else:
        # 根据场景推荐病原体
        possible_pathogens = scenario["common_pathogens"]
        # 只选择在数据库中的病原体
        valid_pathogens = [p for p in possible_pathogens if p in PATHOGENS_DB]
        if not valid_pathogens:
            # 如果没有有效病原体，随机选一个
            pathogen_key = random.choice(list(PATHOGENS_DB.keys()))
        else:
            pathogen_key = random.choice(valid_pathogens)
        pathogen = PATHOGENS_DB[pathogen_key]
    
    # 生成患者信息
    patients = [
        {"age": 65, "gender": "男", "conditions": ["COPD", "吸烟史30年"]},
        {"age": 28, "gender": "女", "conditions": ["健康", "近期无特殊病史"]},
        {"age": 45, "gender": "男", "conditions": ["糖尿病史5年", "血糖控制不佳"]},
        {"age": 72, "gender": "女", "conditions": ["高血压", "心脏病", "长期卧床"]},
        {"age": 35, "gender": "男", "conditions": ["HIV阳性", "CD4计数200"]},
        {"age": 56, "gender": "女", "conditions": ["肾移植术后", "免疫抑制剂使用"]},
        {"age": 8, "gender": "男", "conditions": ["健康", "近期有幼儿园接触史"]},
        {"age": 42, "gender": "女", "conditions": ["妊娠28周", "贫血"]},
        {"age": 50, "gender": "男", "conditions": ["中心静脉置管", "ICU住院"]},
        {"age": 33, "gender": "女", "conditions": ["无基础病", "近期有生食海鲜史"]}
    ]
    patient = random.choice(patients)
    
    # 生成就诊时间
    admission_date = datetime.now() - timedelta(days=random.randint(1, 10))
    
    # 构建案例
    case = {
        "case_id": f"CASE-{random.randint(1000, 9999)}",
        "scenario": scenario["name"],
        "scenario_desc": scenario["description"],
        "pathogen_key": pathogen_key,
        "pathogen": pathogen,
        "patient": patient,
        "specimens": scenario["specimens"],
        "admission_date": admission_date.strftime("%Y-%m-%d"),
        "generated_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "stage_data": {
            "clinical": {
                "chief_complaint": scenario["description"],
                "present_illness": generate_present_illness(scenario["name"], pathogen_key),
                "vitals": generate_vitals(),
                "physical_exam": generate_physical_exam(scenario["name"])
            },
            "gram_stain": generate_gram_stain(pathogen, scenario["specimens"][0]),
            "culture": generate_culture_result(pathogen, scenario["specimens"][0]),
            "identification": generate_identification(pathogen),
            "susceptibility": generate_susceptibility(pathogen)
        },
        "quiz_questions": pathogen.get("quiz_questions", [])
    }
    
    return case

def generate_present_illness(scenario, pathogen):
    """生成现病史"""
    templates = [
        f"患者于{random.randint(1,7)}天前无明显诱因出现不适",
        f"患者因{scenario}来诊，病程{random.randint(3,14)}天",
        f"患者近期有{'抗生素使用史' if random.random()>0.5 else '住院史'}",
        f"患者{'糖尿病' if random.random()>0.7 else '高血压'}病史，本次因症状加重就诊"
    ]
    return random.choice(templates)

def generate_vitals():
    """生成生命体征"""
    fever = random.uniform(36.5, 39.8)
    return {
        "体温": f"{fever:.1f}℃",
        "脉搏": f"{random.randint(60, 120)}次/分",
        "呼吸": f"{random.randint(12, 30)}次/分",
        "血压": f"{random.randint(90, 160)}/{random.randint(60, 100)}mmHg"
    }

def generate_physical_exam(scenario):
    """生成体格检查"""
    exams = {
        "社区获得性肺炎": "双肺呼吸音粗，可闻及湿啰音",
        "医院获得性肺炎": "双肺底湿啰音，呼吸音减弱",
        "呼吸机相关性肺炎": "气道内可见脓性分泌物，双肺散在湿啰音",
        "单纯性尿路感染": "肾区无叩痛，膀胱区轻压痛",
        "复杂性尿路感染": "双肾区叩击痛阳性，脊肋角压痛",
        "原发性血流感染": "皮肤可见瘀点瘀斑，脾脏轻度肿大",
        "导管相关性血流感染": "导管穿刺点红肿，有脓性分泌物",
        "腹腔感染": "腹部压痛、反跳痛，肌紧张",
        "细菌性脑膜炎": "颈强直，Kernig征阳性，Brudzinski征阳性",
        "皮肤软组织感染": "局部红肿、皮温升高、压痛明显，波动感",
        "糖尿病足感染": "足部溃疡，周围红肿，有脓性分泌物，足背动脉搏动减弱",
        "气性坏疽": "创面肿胀明显，有捻发音，恶臭",
        "结核病": "消瘦体型，呼吸音减弱，锁骨上淋巴结肿大",
        "侵袭性真菌病": "口腔可见白膜覆盖，发热不退",
        "感染性腹泻": "腹部弥漫性压痛，肠鸣音活跃"
    }
    return exams.get(scenario, "未见明显异常")

def generate_gram_stain(pathogen, specimen):
    """生成涂片结果"""
    return {
        "specimen": specimen,
        "stain_type": "革兰染色",
        "result": f"找到革兰{pathogen['gram']}{pathogen['morphology']}",
        "cells": f"白细胞{random.randint(10,50)}/HP，上皮细胞{random.randint(1,5)}/HP",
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
    # 常见抗生素
    antibiotics = {
        "青霉素G": ["S", "I", "R"],
        "苯唑西林": ["S", "R"],
        "氨苄西林": ["S", "R"],
        "阿莫西林": ["S", "R"],
        "阿莫西林/克拉维酸": ["S", "I", "R"],
        "哌拉西林": ["S", "I", "R"],
        "哌拉西林/他唑巴坦": ["S", "I", "R"],
        "头孢唑林": ["S", "I", "R"],
        "头孢曲松": ["S", "I", "R"],
        "头孢他啶": ["S", "I", "R"],
        "头孢吡肟": ["S", "I", "R"],
        "亚胺培南": ["S", "R"],
        "美罗培南": ["S", "R"],
        "庆大霉素": ["S", "I", "R"],
        "阿米卡星": ["S", "I", "R"],
        "环丙沙星": ["S", "I", "R"],
        "左氧氟沙星": ["S", "I", "R"],
        "万古霉素": ["S", "R"],
        "利奈唑胺": ["S", "R"],
        "复方新诺明": ["S", "R"],
        "红霉素": ["S", "I", "R"],
        "克林霉素": ["S", "I", "R"],
        "四环素": ["S", "R"],
        "多西环素": ["S", "R"],
        "替加环素": ["S", "R"],
        "多粘菌素B": ["S", "R"],
        "氟康唑": ["S", "SDD", "R"],
        "伏立康唑": ["S", "I", "R"],
        "卡泊芬净": ["S", "R"],
        "两性霉素B": ["S", "R"]
    }
    
    # 根据病原体选择相关抗生素
    if "Staphylococcus" in pathogen['name_cn']:
        abx_list = ["青霉素G", "苯唑西林", "头孢曲松", "万古霉素", "利奈唑胺", "庆大霉素", "环丙沙星", "复方新诺明", "克林霉素", "红霉素"]
    elif "Streptococcus" in pathogen['name_cn']:
        abx_list = ["青霉素G", "头孢曲松", "万古霉素", "利奈唑胺", "红霉素", "克林霉素"]
    elif "Enterococcus" in pathogen['name_cn']:
        abx_list = ["青霉素G", "氨苄西林", "万古霉素", "利奈唑胺", "庆大霉素", "环丙沙星"]
    elif "Escherichia" in pathogen['name_cn'] or "Klebsiella" in pathogen['name_cn']:
        abx_list = ["氨苄西林", "头孢曲松", "头孢他啶", "亚胺培南", "美罗培南", "庆大霉素", "阿米卡星", "环丙沙星", "左氧氟沙星", "复方新诺明"]
    elif "Proteus" in pathogen['name_cn']:
        abx_list = ["氨苄西林", "头孢曲松", "头孢他啶", "亚胺培南", "庆大霉素", "阿米卡星", "环丙沙星", "复方新诺明"]
    elif "Salmonella" in pathogen['name_cn'] or "Shigella" in pathogen['name_cn']:
        abx_list = ["氨苄西林", "头孢曲松", "环丙沙星", "阿奇霉素", "复方新诺明"]
    elif "Pseudomonas" in pathogen['name_cn']:
        abx_list = ["头孢他啶", "头孢吡肟", "亚胺培南", "美罗培南", "庆大霉素", "阿米卡星", "环丙沙星", "左氧氟沙星", "多粘菌素B"]
    elif "Acinetobacter" in pathogen['name_cn']:
        abx_list = ["头孢他啶", "头孢吡肟", "亚胺培南", "美罗培南", "阿米卡星", "环丙沙星", "左氧氟沙星", "复方新诺明", "多粘菌素B"]
    elif "Stenotrophomonas" in pathogen['name_cn']:
        abx_list = ["复方新诺明", "左氧氟沙星", "头孢他啶"]
    elif "Vibrio" in pathogen['name_cn']:
        abx_list = ["氨苄西林", "头孢曲松", "环丙沙星", "多西环素"]
    elif "Bacillus" in pathogen['name_cn']:
        abx_list = ["青霉素G", "环丙沙星", "万古霉素"]
    elif "Listeria" in pathogen['name_cn']:
        abx_list = ["氨苄西林", "庆大霉素", "复方新诺明"]
    elif "Mycobacterium" in pathogen['name_cn']:
        abx_list = ["异烟肼", "利福平", "乙胺丁醇", "吡嗪酰胺", "链霉素", "左氧氟沙星", "阿米卡星"]
    elif "Clostridium" in pathogen['name_cn']:
        abx_list = ["青霉素G", "克林霉素", "甲硝唑"]
    elif "Bacteroides" in pathogen['name_cn']:
        abx_list = ["甲硝唑", "哌拉西林/他唑巴坦", "亚胺培南"]
    elif "Candida" in pathogen['name_cn']:
        abx_list = ["氟康唑", "伏立康唑", "卡泊芬净", "两性霉素B"]
    elif "Cryptococcus" in pathogen['name_cn']:
        abx_list = ["氟康唑", "两性霉素B", "氟胞嘧啶"]
    elif "Aspergillus" in pathogen['name_cn']:
        abx_list = ["伏立康唑", "两性霉素B", "卡泊芬净"]
    else:
        abx_list = list(antibiotics.keys())[:8]
    
    # 生成药敏结果
    results = {}
    for abx in abx_list[:10]:  # 限制数量
        if abx in antibiotics:
            # 考虑天然耐药
            if abx in pathogen.get('natural_resistance', []):
                results[abx] = "R"
            else:
                results[abx] = random.choice(antibiotics[abx])
    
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
    
    # 病原体选择
    pathogen_options = ["随机生成"] + list(PATHOGENS_DB.keys())
    selected_pathogen = st.selectbox("选择病原体", pathogen_options)
    
    # 教学模式开关
    st.markdown("---")
    st.subheader("📝 教学模式")
    quiz_mode = st.toggle("开启问答模式", value=st.session_state.quiz_mode)
    if quiz_mode != st.session_state.quiz_mode:
        st.session_state.quiz_mode = quiz_mode
        st.session_state.show_answer = False
        st.rerun()
    
    if st.session_state.quiz_mode:
        st.info("问答模式：请先回答问题，点击「查看答案」获取解析")
    
    # 生成按钮
    if st.button("🔄 生成新案例", type="primary", use_container_width=True):
        scenario_name = None if selected_scenario == "随机生成" else selected_scenario
        pathogen_name = None if selected_pathogen == "随机生成" else selected_pathogen
        st.session_state.current_case = generate_case(scenario_name, pathogen_name)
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
            st.caption(f"{case['case_id']} - {case['scenario']} - {case['pathogen']['name_cn']}")
    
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
    st.caption("确保防火墙允许8501端口")

# ========== 主界面 ==========
if st.session_state.current_case:
    case = st.session_state.current_case
    
    # 案例头部信息
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.info(f"**案例ID**\n{case['case_id']}")
    with col2:
        st.info(f"**场景**\n{case['scenario']}")
    with col3:
        st.info(f"**病原体**\n{case['pathogen']['name_cn']}")
    with col4:
        st.info(f"**患者**\n{case['patient']['age']}岁{case['patient']['gender']}")
    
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
        st.header("🏥 临床资料")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("患者信息")
            st.write(f"**年龄/性别：** {case['patient']['age']}岁/{case['patient']['gender']}")
            st.write(f"**基础疾病：** {', '.join(case['patient']['conditions'])}")
            st.write(f"**就诊日期：** {case['admission_date']}")
            
            st.subheader("主诉")
            st.write(case['stage_data']['clinical']['chief_complaint'])
            
            st.subheader("现病史")
            st.write(case['stage_data']['clinical']['present_illness'])
        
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
        
        # 转换为表格数据
        susc_data = []
        for abx, result in susc.items():
            color = "🟢" if result == "S" else "🟡" if result == "I" else "🔴" if result == "R" else "⚪"
            interpretation = "敏感" if result == "S" else "中介" if result == "I" else "耐药" if result == "R" else result
            susc_data.append({
                "抗菌药物": abx,
                "结果": result,
                "解释": interpretation,
                "": color
            })
        
        df = pd.DataFrame(susc_data)
        st.dataframe(df, use_container_width=True, hide_index=True)
        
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
    
    # ========== 问答模式 ==========
    if st.session_state.quiz_mode and case.get('quiz_questions'):
        st.markdown("---")
        st.header("📝 随堂测试")
        
        # 随机选择一个题目（或者可以设计成轮询）
        if 'current_question_idx' not in st.session_state:
            st.session_state.current_question_idx = 0
        
        questions = case['quiz_questions']
        if questions:
            q_idx = st.session_state.current_question_idx % len(questions)
            q = questions[q_idx]
            
            st.subheader(f"问题 {q_idx + 1}: {q['q']}")
            
            # 作答区域
            user_answer = st.text_area("请输入你的答案:", key="quiz_answer", height=100)
            
            col1, col2 = st.columns(2)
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
            
            # 显示答案
            if st.session_state.show_answer:
                st.markdown("---")
                st.subheader("📋 答案解析")
                
                col1, col2 = st.columns(2)
                with col1:
                    st.info(f"**你的答案：**\n{st.session_state.user_answer if st.session_state.user_answer else '未作答'}")
                with col2:
                    st.success(f"**参考答案：**\n{q['a']}")
                
                # 简单判断（可选）
                if st.session_state.user_answer and q['a'].lower() in st.session_state.user_answer.lower():
                    st.success("✅ 答案方向正确！")
                elif st.session_state.user_answer:
                    st.warning("⚠️ 答案与参考不一致，请核对")
    
    # ========== AI 对话助手 ==========
    st.markdown("---")
    st.header("💬 智能助教")
    
    # 显示历史消息
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # 输入框
    if prompt := st.chat_input("请输入您的问题（如：这个结果提示什么病？下一步该做什么检查？）"):
        # 添加用户消息
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # 生成AI回复
        with st.chat_message("assistant"):
            # 构建上下文
            case_info = f"""
            当前案例：
            - 场景：{case['scenario']}
            - 病原体：{case['pathogen']['name_cn']}
            - 当前阶段：{stages[current_stage]}
            """
            
            # 简单的规则回复
            if "什么病" in prompt or "诊断" in prompt:
                response = f"根据当前检验结果，高度提示 **{case['pathogen']['name_cn']}** 感染。{case['pathogen']['clinical_significance']}"
            elif "下一步" in prompt:
                next_stage_idx = min(current_stage + 1, 4)
                response = f"建议等待 **{stages[next_stage_idx]}** 结果，结合临床综合判断。"
            elif "药敏" in prompt or "抗生素" in prompt:
                response = f"该菌对部分抗生素可能耐药（天然耐药：{', '.join(case['pathogen'].get('natural_resistance', ['无']))}）。临床治疗可考虑：{case['pathogen']['treatment']}"
            elif "菌落" in prompt or "形态" in prompt:
                response = f"{case['pathogen']['name_cn']}的菌落特征：{case['pathogen']['colony']}"
            elif "生化" in prompt or "鉴定" in prompt:
                response = f"{case['pathogen']['name_cn']}的生化特征：{case['pathogen']['biochemistry']}"
            else:
                response = f"您想了解关于{case['pathogen']['name_cn']}的哪个方面？我可以告诉您：\n- 菌落特征\n- 生化鉴定\n- 临床意义\n- 治疗方案"
            
            st.markdown(response)
            st.session_state.messages.append({"role": "assistant", "content": response})

else:
    # 初始状态
    st.info("👈 请在侧边栏点击「生成新案例」开始")
    
    # 功能介绍
    st.markdown("""
    ## 🎯 系统功能
    
    本系统专为微生物检验教学设计的智能案例生成工具，具有以下特点：
    
    ### 🔬 时间轴推演
    - 分阶段展示检验结果（临床→涂片→培养→鉴定→药敏）
    - 模拟真实检验流程，培养阶段性判断能力
    
    ### 🧫 专业知识库
    - 内置 **20种** 常见病原菌详细资料
    - 涵盖革兰染色、菌落形态、生化鉴定、药敏谱等
    - 包括革兰阳性菌、革兰阴性菌、厌氧菌、真菌、分枝杆菌等
    
    ### 📝 问答教学模式
    - 开启问答模式后，系统会提供随堂测试题
    - 先作答，后看答案，促进主动学习
    - 包含常见考点和知识点
    
    ### 💊 药敏规则训练
    - 自动考虑天然耐药特性
    - 培养检验报告审核能力
    
    ### 🤖 AI助教问答
    - 随时提问，获得针对性解答
    - 结合当前案例阶段提供指导
    
    ### 🌐 网络共享
    - 本系统支持局域网内共享
    - 教师机运行后，学生可通过IP地址访问
    
    ### 使用方式：
    1. 在侧边栏选择临床场景和病原体（或随机生成）
    2. 点击「生成新案例」
    3. 按时间轴逐步查看检验结果
    4. 开启「问答模式」进行随堂测试
    5. 在对话框提问获取教学指导
    """)

# 底部
st.markdown("---")
col1, col2 = st.columns(2)
with col1:
    st.caption("🦠 微生物检验智能教学系统 v2.0 | 专为检验医学教育设计")
with col2:
    st.caption(f"📡 局域网访问: http://{get_local_ip()}:8501")

# 侧边栏底部提示
st.sidebar.markdown("---")
st.sidebar.caption("💡 提示：开启问答模式后，系统会在案例下方显示随堂测试题")
