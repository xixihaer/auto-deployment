import json
from db_utils import DBUtils
from llm_utils import LLMFactory

class DeploymentAgent:
    def __init__(self, config_path="config.yaml"):
        self.db = DBUtils(config_path)
        self.llm = LLMFactory.create_llm(config_path)

    def parse_user_input(self, user_input):
        """
        使用 LLM 将用户输入解析为结构化的表名和条件对。
        预期输出格式：包含 'table' 和 'condition' 键的对象列表的 JSON。
        """
        prompt = f"""
        你是一个数据库部署助手。
        请从以下用户请求中提取表名和 SQL WHERE 条件。
        如果用户提到多个表，请提取每个表的条件。
        如果一个条件适用于所有表，请重复该条件。
        如果用户未指定某个表的条件，请将该表的条件设为 "1=1"（表示导出全表）。
        
        只返回一个有效的 JSON 字符串，不要使用 markdown 格式。
        JSON 应该是一个对象列表，每个对象包含：
        - "table": 表名
        - "condition": SQL WHERE 子句（不包含单词 'WHERE'）
        
        用户请求: "{user_input}"
        
        示例 1:
        输入: "Get config from app_config where app_id=10 and users where id=5"
        输出: [{{"table": "app_config", "condition": "app_id=10"}}, {{"table": "users", "condition": "id=5"}}]

        示例 2 (多表共用条件):
        输入: "导出 tableA, tableB 中 id=100 的数据"
        输出: [{{"table": "tableA", "condition": "id=100"}}, {{"table": "tableB", "condition": "id=100"}}]

        示例 3 (无条件/全表):
        输入: "导出 tableA 和 tableB 的所有数据"
        输出: [{{"table": "tableA", "condition": "1=1"}}, {{"table": "tableB", "condition": "1=1"}}]
        """
        
        response = self.llm.generate(prompt)
        # 清理潜在的 markdown 代码块
        clean_response = response.strip().replace("```json", "").replace("```", "")
        
        try:
            return json.loads(clean_response)
        except json.JSONDecodeError:
            print(f"解析 LLM 响应失败: {response}")
            return []

    def generate_deployment_script(self, user_input):
        """
        主编排方法。
        1. 解析输入。
        2. 查询数据库。
        3. 生成 SQL。
        """
        print(f"正在分析请求: {user_input}...")
        parsed_requests = self.parse_user_input(user_input)
        
        if not parsed_requests:
            return "无法理解请求或识别表/条件。"

        full_script = []
        full_script.append("-- 自动生成的部署脚本")
        full_script.append(f"-- 来源请求: {user_input}\n")

        for req in parsed_requests:
            table = req.get('table')
            condition = req.get('condition')
            
            print(f"正在处理表: {table}，条件: {condition}")
            
            df = self.db.query_data(table, condition)
            
            if df is None:
                full_script.append(f"-- 查询表 {table} 时出错")
                continue
                
            if df.empty:
                full_script.append(f"-- 未找到符合条件 {condition} 的 {table} 数据")
                continue
            
            full_script.append(f"-- {table} 的数据 (行数: {len(df)})")
            inserts = self.db.generate_insert_statements(table, df)
            full_script.extend(inserts)
            full_script.append("") # 空行分隔符

        return "\n".join(full_script)
