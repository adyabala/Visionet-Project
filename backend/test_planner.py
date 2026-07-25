from orchestrator.planner import Planner

planner = Planner()

plan = planner.create_plan({
    "company": "Apple",
    "period": "1 Year"
})

print(plan)