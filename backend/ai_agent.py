from typing import Dict, Any
import openai
import json
import os
from dotenv import load_dotenv

load_dotenv()

class AIAgent:
    def __init__(self):
        openai.api_key = os.getenv("OPENAI_API_KEY")
        
    async def process_query(
        self,
        query: str,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Process a natural language query about the data"""
        
        # Prepare context for the AI
        prompt = self._build_prompt(query, context)
        
        try:
            # Get response from GPT
            response = await openai.ChatCompletion.acreate(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": """You are a data analyst AI that helps users analyze data.
                    Your responses should include SQL queries to extract relevant data and visualization specifications.
                    Format your response as JSON with fields: answer_text, sql, viz_spec"""},
                    {"role": "user", "content": prompt}
                ]
            )
            
            # Parse the response
            content = response.choices[0].message.content
            result = json.loads(content)
            
            return {
                "type": "answer",
                "data": {
                    "text": result["answer_text"],
                    "sql": result["sql"],
                    "visualization": result["viz_spec"]
                }
            }
            
        except Exception as e:
            return {
                "type": "error",
                "message": f"Error processing query: {str(e)}"
            }
    
    def _build_prompt(self, query: str, context: Dict[str, Any]) -> str:
        """Build a prompt for the AI including data context"""
        tables_info = []
        
        for table_name, table_data in context["tables"].items():
            schema_info = "\n".join([
                f"- {col}: {dtype}"
                for col, dtype in table_data["schema"].items()
            ])
            corr_info = ""
            if "correlations" in table_data and isinstance(table_data["correlations"], list) and len(table_data["correlations"]):
                corr_info = "\nCorrelations:\n" + "\n".join([
                    f"- Com tabela '{corr['table']}' pela coluna '{corr['column']}' (tipo: {corr['type']}, overlap: {corr['overlap']}%)"
                    for corr in table_data["correlations"]
                ])
            tables_info.append(f"""
Tabela: {table_data.get('title', table_name)}
Schema:
{schema_info}
Amostra:
{json.dumps(table_data["sample"], indent=2)}
{corr_info}
""")
        
        return f"""
Available Data Tables:
{"".join(tables_info)}

User Question: {query}

Respond with a JSON object containing:
1. answer_text: Your analysis and explanation
2. sql: SQL query to get the relevant data
3. viz_spec: Plotly visualization specification for the data

Example format:
{{
    "answer_text": "Based on the data...",
    "sql": "SELECT * FROM table_0 WHERE...",
    "viz_spec": {{
        "type": "bar",
        "x": "column_name",
        "y": "column_name",
        "title": "Chart Title"
    }}
}}
"""