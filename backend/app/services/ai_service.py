import json
import logging
import google.generativeai as genai
from app.config import get_settings
from app.tools.sql_tool import SQLTool
from app.tools.csv_tool import CSVTool
from app.tools.document_tool import DocumentTool
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)
settings = get_settings()

genai.configure(api_key=settings.gemini_api_key)

TOOLS_SCHEMA = [
    {
        "name": "query_database",
        "description": "Query the SQL database for structured movie, viewer, and performance data.",
        "parameters": {
            "type": "object",
            "properties": {
                "query_name": {
                    "type": "string",
                    "enum": [
                        "top_movies_by_views",
                        "genre_performance",
                        "movie_detail",
                        "regional_engagement",
                        "compare_movies",
                        "marketing_effectiveness"
                    ],
                    "description": "The named query to run"
                },
                "params": {
                    "type": "object",
                    "description": "Query parameters"
                }
            },
            "required": ["query_name"]
        }
    },
    {
        "name": "search_documents",
        "description": "Search internal PDF reports for qualitative insights and recommendations.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Natural language search query"
                },
                "n_results": {
                    "type": "integer",
                    "description": "Number of results to return"
                }
            },
            "required": ["query"]
        }
    },
    {
        "name": "query_csv",
        "description": "Query CSV datasets for summaries, top records, and filtered data.",
        "parameters": {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["summary", "top", "filter"]
                },
                "dataset": {
                    "type": "string",
                    "enum": [
                        "movies",
                        "viewers",
                        "watch_activity",
                        "reviews",
                        "marketing_spend",
                        "regional_performance"
                    ]
                },
                "sort_by": {"type": "string"},
                "top_n": {"type": "integer"},
                "filters": {"type": "object"}
            },
            "required": ["action", "dataset"]
        }
    }
]

SYSTEM_PROMPT = """You are a secure internal analytics assistant for an entertainment company.

You have 3 tools:
- query_database: SQL structured data like views, completions, revenue, marketing
- search_documents: PDF reports with qualitative insights and strategy
- query_csv: CSV summaries, top records, and filters

Always follow these rules:
1. Use multiple tools when a question benefits from combined sources
2. Always mention which sources your answer is based on
3. Never expose raw viewer IDs or any personal information
4. Format numbers clearly like 1.2M views or $450K spend or 78% completion rate
5. Be analytical and give actionable business insights"""


class AIService:
    def __init__(self, db: AsyncSession):
        self.sql_tool = SQLTool(db)
        self.csv_tool = CSVTool()
        self.doc_tool = DocumentTool()
        self.model = genai.GenerativeModel(
            model_name="gemini-1.5-flash",
            system_instruction=SYSTEM_PROMPT,
            tools=[{"function_declarations": TOOLS_SCHEMA}]
        )

    async def _run_tool(self, name: str, args: dict) -> str:
        try:
            if name == "query_database":
                params = args.get("params", {})
                if "titles" in params and isinstance(params["titles"], list):
                    params["titles"] = tuple(t.lower() for t in params["titles"])
                result = await self.sql_tool.execute_query(args["query_name"], params)
            elif name == "search_documents":
                result = self.doc_tool.search(
                    args["query"],
                    args.get("n_results", 4)
                )
            elif name == "query_csv":
                action = args["action"]
                dataset = args["dataset"]
                if action == "summary":
                    result = self.csv_tool.get_summary(dataset)
                elif action == "top":
                    result = self.csv_tool.query_top(
                        dataset,
                        args.get("sort_by", "id"),
                        args.get("top_n", 10)
                    )
                elif action == "filter":
                    result = self.csv_tool.filter_data(
                        dataset,
                        args.get("filters", {})
                    )
                else:
                    result = {"error": "Unknown action"}
            else:
                result = {"error": f"Unknown tool: {name}"}
            return json.dumps(result, default=str)
        except Exception as e:
            logger.error(f"Tool error [{name}]: {e}")
            return json.dumps({"error": str(e)})

    async def chat(self, messages: list) -> dict:
        tool_trace = []

        history = []
        for msg in messages[:-1]:
            role = "user" if msg["role"] == "user" else "model"
            history.append({
                "role": role,
                "parts": [msg["content"]]
            })

        chat_session = self.model.start_chat(history=history)
        last_message = messages[-1]["content"]

        for _ in range(8):
            try:
                response = chat_session.send_message(last_message)
            except Exception as e:
                logger.error(f"Gemini API error: {e}")
                return {
                    "response": f"AI error: {str(e)}",
                    "tool_trace": tool_trace
                }

            tool_calls_found = False
            tool_responses = []

            for part in response.parts:
                if hasattr(part, "function_call") and part.function_call.name:
                    tool_calls_found = True
                    fn = part.function_call
                    tool_name = fn.name
                    tool_args = dict(fn.args)

                    logger.info(f"Tool called: {tool_name}")
                    result_str = await self._run_tool(tool_name, tool_args)

                    tool_trace.append({
                        "tool": tool_name,
                        "input": tool_args,
                        "result_preview": result_str[:400]
                    })

                    tool_responses.append(
                        genai.protos.Part(
                            function_response=genai.protos.FunctionResponse(
                                name=tool_name,
                                response={"result": json.loads(result_str)}
                            )
                        )
                    )

            if tool_calls_found and tool_responses:
                last_message = tool_responses
                continue

            final_text = ""
            for part in response.parts:
                if hasattr(part, "text") and part.text:
                    final_text += part.text

            if final_text:
                return {
                    "response": final_text,
                    "tool_trace": tool_trace
                }

        return {
            "response": "Reached maximum reasoning steps.",
            "tool_trace": tool_trace
        }