import time
import json
import random

# ==========================================
# 1. 模拟基础组件 (基础设施层)
# ==========================================

# 模拟的本地专业医学文献/通路数据库 (替代真实的向量数据库 Chroma/Milvus)
MOCK_MEDICAL_DATABASE = {
    "SLE": [
        {"id": "PMID:3123456", "title": "Type I Interferon in Systemic Lupus Erythematosus", "content": "I型干扰素(IFN-I)在SLE的发病机制中起核心作用，导致下游JAK-STAT通路异常激活。"},
        {"id": "PMID:3123457", "title": "ANA and autoantibodies mechanism", "content": "抗核抗体(ANA)阳性是自身免疫性疾病的标志，常伴随B细胞耐受性丧失。"}
    ],
    "RA": [
        {"id": "PMID:4123456", "title": "TNF-alpha inhibitors in Rheumatoid Arthritis", "content": "TNF-α是类风湿性关节炎滑膜炎症的关键驱动因子。"}
    ]
}

# 模拟大模型接口调用 (实际落地时替换为 requests.post 调用真实 LLM API)
def call_llm(system_prompt: str, user_prompt: str, simulate_delay: int = 2) -> str:
    """模拟 LLM 生成回复，并计算虚拟的 Token 消耗"""
    print(f"\n[系统] 正在调用 LLM (等待 {simulate_delay} 秒模拟推理耗时)...")
    time.sleep(simulate_delay)
    
    # 简单的路由逻辑，模拟 LLM 根据不同的 Prompt 做出不同的分析
    if "检索策略" in system_prompt:
        return "['SLE', 'ANA', 'Interferon pathway', 'Autoimmunity']"
    
    elif "通路分析" in system_prompt:
        return json.dumps({
            "key_proteins": ["IFN-alpha", "JAK1", "STAT1", "B-cell receptor"],
            "pathways": ["Type I IFN signaling pathway", "B cell activation"],
            "risk_factors": ["High ANA titer", "Immune complex deposition"]
        }, ensure_ascii=False, indent=2)
        
    elif "临床诊断推理" in system_prompt:
        return """
基于提供的文献和数据，生成以下综合分析报告：
1. **表型关联**：患者持续低热、关节痛及ANA阳性，高度契合系统性红斑狼疮(SLE)的早期临床表现。
2. **分子机制**：文献 [PMID:3123456] 表明，I型干扰素通路异常是核心驱动因素，导致下游 JAK-STAT 级联反应。文献 [PMID:3123457] 证实 B 细胞耐受丧失导致 ANA 产生。
3. **潜在靶点建议**：建议关注 IFNAR 拮抗剂或 JAK 抑制剂在当前表型下的抑制潜力。
4. **置信度评估**：高 (依据 2 篇核心一区文献)。
        """
    return "LLM 默认回复"

# ==========================================
# 2. Agent 定义 (核心逻辑层)
# ==========================================

class RetrievalAgent:
    """检索 Agent：负责将自然语言转化为检索关键词，并查询数据库"""
    def __init__(self):
        self.role = "高级生物医学文献检索专家"
        
    def run(self, clinical_phenotype: str) -> list:
        print(f"\n=== [Agent 1: 检索 Agent] 开始工作 ===")
        print(f"输入表型: {clinical_phenotype}")
        
        # 1. 调用 LLM 提取检索关键词
        prompt = f"请根据以下临床表型，提取用于数据库检索的医学Mesh词汇：{clinical_phenotype}"
        keywords_str = call_llm(f"你是一个{self.role}，请输出包含检索策略的数组。", prompt, 1)
        print(f"-> LLM 提取的检索策略: {keywords_str}")
        
        # 2. 模拟从数据库中拉取文献
        print("-> 正在向量数据库中执行语义检索...")
        time.sleep(1)
        # 简单模拟：只要包含 SLE 相关字眼就返回 SLE 库
        retrieved_docs = MOCK_MEDICAL_DATABASE.get("SLE", []) 
        print(f"-> 检索到 {len(retrieved_docs)} 篇高相关性文献。")
        return retrieved_docs

class AnalysisAgent:
    """分析 Agent：负责阅读文献并提取结构化的生物标志物和通路信息"""
    def __init__(self):
        self.role = "计算生物学与多组学分析专家"
        
    def run(self, retrieved_docs: list) -> dict:
        print(f"\n=== [Agent 2: 分析 Agent] 开始工作 ===")
        
        # 将文献内容拼接传给 LLM
        docs_context = "\n".join([f"[{doc['id']}] {doc['content']}" for doc in retrieved_docs])
        prompt = f"请阅读以下文献片段，提取关键蛋白质、信号通路和风险因子，以JSON格式输出：\n{docs_context}"
        
        result_json = call_llm(f"你是一个{self.role}，擅长蛋白质网络和通路分析。", prompt, 2)
        print("-> 结构化信息提取完成:")
        print(result_json)
        return json.loads(result_json)

class ReasoningAgent:
    """推理 Agent：综合所有信息，生成最终带有溯源的临床报告"""
    def __init__(self):
        self.role = "首席临床遗传学与病理生理学专家"
        
    def run(self, phenotype: str, docs: list, pathways: dict) -> str:
        print(f"\n=== [Agent 3: 推理/总结 Agent] 开始工作 (长链推理) ===")
        
        docs_context = "\n".join([f"[{doc['id']}] {doc['content']}" for doc in docs])
        pathways_context = json.dumps(pathways, ensure_ascii=False)
        
        prompt = f"""
        患者原始表型：{phenotype}
        参考证据来源：{docs_context}
        提取的分子通路：{pathways_context}
        
        请进行长链逻辑推理，将表型、分子机制与文献证据串联起来，生成一份专业的辅助诊断与靶点分析报告。
        """
        
        report = call_llm(f"你是一个{self.role}，请执行临床诊断推理。", prompt, 3)
        return report

# ==========================================
# 3. 主控制流 (编排层)
# ==========================================

def orchestrate_clinical_workflow(phenotype_input: str):
    print("="*50)
    print("启动医疗辅助诊断多 Agent 协作流")
    print("="*50)
    
    start_time = time.time()
    
    # 实例化 Agents
    retriever = RetrievalAgent()
    analyzer = AnalysisAgent()
    reasoner = ReasoningAgent()
    
    # 阶段 1：检索
    docs = retriever.run(phenotype_input)
    
    # 阶段 2：分析
    if not docs:
        print("未检索到相关文献，流程终止。")
        return
    extracted_data = analyzer.run(docs)
    
    # 阶段 3：长链推理
    final_report = reasoner.run(phenotype_input, docs, extracted_data)
    
    # 输出结果与 Token 统计模拟
    end_time = time.time()
    mock_tokens_used = random.randint(12000, 18000) # 模拟单次对话的上下文消耗
    
    print("\n" + "="*50)
    print("✅ 多 Agent 协作执行完毕 | 最终输出报告：")
    print("="*50)
    print(final_report)
    print("="*50)
    print(f"⏱️ 总耗时: {end_time - start_time:.2f} 秒")
    print(f"🪙 预估单次完整流程 Token 消耗: {mock_tokens_used} Tokens (上下文包含多篇PDF文献解析)")
    print(f"📈 若按每日 500 次查询预估，日耗 Token 约 {mock_tokens_used * 500 / 10000:.0f} 万。")
    print("="*50)

# ==========================================
# 4. 执行入口
# ==========================================
if __name__ == "__main__":
    # 模拟医生的输入
    test_phenotype = "患者表现为持续性低热、多发性关节痛，实验室检查示抗核抗体(ANA) 1:320 阳性，疑似处于自身免疫激活状态。"
    orchestrate_clinical_workflow(test_phenotype)