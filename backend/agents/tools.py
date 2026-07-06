import json
from repositories.plan_repository import GoalRepository, PlanRepository
from repositories.pantry_repository import PantryRepository
from services.planning_engine import PlanningEngine
from utils.logger import logger

class ToolExecutor:
    def __init__(self):
        self.goal_repo = GoalRepository()
        self.plan_repo = PlanRepository()
        self.pantry_repo = PantryRepository()
        self.planning_engine = PlanningEngine()

    @property
    def tool_schemas(self) -> list[dict]:
        return [
            {
                "type": "function",
                "function": {
                    "name": "create_goal",
                    "description": "Create a new health, fitness, or nutrition goal for the user.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "title": {"type": "string", "description": "Short title for the goal, e.g. 'Lose 5 lbs'"},
                            "description": {"type": "string", "description": "Detailed description of the goal and motivation."},
                            "target_date": {"type": "string", "description": "Target completion date in YYYY-MM-DD format."}
                        },
                        "required": ["title", "description", "target_date"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "add_pantry_item",
                    "description": "Add an ingredient or food item to the user's pantry.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "name": {"type": "string", "description": "Name of the food item, e.g., 'Chicken Breast'"},
                            "quantity": {"type": "number", "description": "Amount or quantity."},
                            "unit": {"type": "string", "description": "Unit of measurement, e.g., 'lbs', 'oz', 'pieces'"},
                            "category": {"type": "string", "description": "Category: Produce, Meat, Dairy, Pantry, etc."}
                        },
                        "required": ["name", "quantity", "unit", "category"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "generate_plan",
                    "description": "Generate a new meal plan based on the user's goals.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "plan_type": {"type": "string", "enum": ["daily", "weekly"], "description": "Type of plan to generate"}
                        },
                        "required": ["plan_type"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "generate_pdf_report",
                    "description": "Generates a PDF document for the user's current meal plan or pantry inventory.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "report_type": {
                                "type": "string",
                                "enum": ["plan", "pantry"],
                                "description": "The type of report to generate: 'plan' for the latest meal plan, or 'pantry' for the current pantry inventory."
                            }
                        },
                        "required": ["report_type"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "check_expiring_pantry",
                    "description": "Check the user's pantry for items expiring soon to proactively warn them and reduce food waste.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "days": {"type": "integer", "description": "Number of days ahead to check for expiration (default 7)."}
                        }
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "suggest_recipes_from_pantry",
                    "description": "Suggest recipes strictly using ingredients currently available in the user's pantry.",
                    "parameters": {
                        "type": "object",
                        "properties": {}
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "send_sms_notification",
                    "description": "Send an SMS text message to the user.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "message": {"type": "string", "description": "The text message content to send."}
                        },
                        "required": ["message"]
                    }
                }
            }
        ]

    async def execute_tool(self, user_id: str, tool_name: str, arguments: str) -> str:
        """Execute the tool based on the name and JSON arguments."""
        try:
            args = json.loads(arguments) if arguments else {}
            logger.info(f"[ToolExecutor] Executing {tool_name} with args {args}")

            if tool_name == "create_goal":
                args["status"] = "active"
                goal = await self.goal_repo.create_goal(user_id, args)
                return f"Successfully created goal: {goal['title']} (ID: {goal['id']})"

            elif tool_name == "add_pantry_item":
                item = await self.pantry_repo.add_item(user_id, args)
                return f"Successfully added {item.quantity} {item.unit} of {item.name} to the pantry."

            elif tool_name == "generate_plan":
                goals = await self.goal_repo.get_active_goals(user_id)
                plan_type = args.get("plan_type", "weekly")
                if plan_type == "weekly":
                    plan_data = self.planning_engine.generate_weekly_plan(goals=goals)
                else:
                    primary_goal = goals[0] if goals else None
                    plan_data = self.planning_engine.generate_daily_plan(goal=primary_goal)
                
                plan_data["user_id"] = user_id
                stored = await self.plan_repo.create_plan(user_id, plan_data)
                return f"Successfully generated {plan_type} plan with {len(stored.get('weekly_plan', []))} days."

            elif tool_name == "generate_pdf_report":
                return await self.generate_pdf_report(user_id, args)

            elif tool_name == "check_expiring_pantry":
                days = args.get("days", 7)
                expiring = await self.pantry_repo.get_expiring_items(user_id, days)
                if not expiring:
                    return f"You have no items expiring in the next {days} days."
                msg = f"Items expiring within {days} days:\n"
                for item in expiring:
                    msg += f"- {item.name} (expires: {item.expiration_date})\n"
                return msg

            elif tool_name == "suggest_recipes_from_pantry":
                pantry = await self.pantry_repo.get_inventory(user_id)
                if not pantry:
                    return "The pantry is currently empty. Please add items to suggest recipes."
                pantry_list = [f"{p.quantity or ''} {p.unit or ''} {p.name}".strip() for p in pantry]
                return f"Pantry inventory: {', '.join(pantry_list)}. Please suggest 1-3 simple recipes that primarily use these ingredients to avoid food waste."

            elif tool_name == "send_sms_notification":
                message = args.get("message", "")
                if not message:
                    return "Message content is required."
                # Simulate SMS sending if no Twilio client setup
                logger.info(f"[SMS SIMULATION] Sent to user {user_id}: {message}")
                return f"Successfully sent SMS notification to user."

            else:
                return f"Error: Tool {tool_name} not found."

        except Exception as e:
            logger.error(f"[ToolExecutor] Error executing {tool_name}: {e}")
            return f"Failed to execute tool {tool_name}: {str(e)}"

    async def generate_pdf_report(self, user_id: str, args: dict) -> str:
        report_type = args.get("report_type")
        if report_type == "plan":
            return f"I have successfully generated a PDF of your meal plan! You can download it at: /api/export/pdf/plan/{user_id}"
        elif report_type == "pantry":
            return f"I have successfully generated a PDF of your pantry! You can download it at: /api/export/pdf/pantry/{user_id}"
        return "Invalid report type specified."
