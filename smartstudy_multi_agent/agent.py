"""NPTEL workshop Task 2: SmartStudy sequential/parallel/loop agent."""
import os
from google.adk.agents import LlmAgent, SequentialAgent, ParallelAgent, LoopAgent

MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")

coordinator_agent = LlmAgent(
    name="coordinator_agent", model=MODEL,
    description="Extracts the student's exam and study requirements.",
    instruction="""Read the student's request. Extract subject, days remaining,
current knowledge level, topics, and available study hours per day.
If important information is missing, make a reasonable explicitly labeled
assumption and proceed. Do not create the study plan yet.""",
    output_key="student_requirements",
)

planning_agent = LlmAgent(
    name="planning_agent", model=MODEL,
    description="Prepares a planning brief for the specialist agents.",
    instruction="""Student requirements:\n{student_requirements}\n
Prepare a planning brief: subject, number of days, current level, topics,
study hours daily, total available time and planning considerations.
Do not create the final plan.""",
    output_key="planning_brief",
)

topic_agent = LlmAgent(
    name="topic_agent", model=MODEL,
    description="Estimates priorities and difficulties for each topic.",
    instruction="""Planning brief:\n{planning_brief}\n
Analyze every topic: its priority (High/Medium/Low), difficulty,
recommended study focus and important concepts. Consider time,
dependencies and level. Do not create a day-wise schedule.""",
    output_key="topic_analysis",
)

practice_agent = LlmAgent(
    name="practice_agent", model=MODEL,
    description="Suggests realistic practice requirements.",
    instruction="""Planning brief:\n{planning_brief}\n
For every topic recommend a number and type of questions/problems:
concept, coding, mixed, or mock test. Allocate more effort to weak and
important topics while respecting the total available study time.
Do not create the final schedule.""",
    output_key="practice_plan",
)

schedule_agent = LlmAgent(
    name="schedule_agent", model=MODEL,
    description="Creates a realistic day-wise time structure.",
    instruction="""Planning brief:\n{planning_brief}\n
Create a time allocation framework using days remaining, hours/day,
number of topics and current level. Include concepts, practice,
revision, testing and final preparation. Avoid days with only new topics.
Return a schedule framework, not the final plan.""",
    output_key="schedule_plan",
)

parallel_analysis = ParallelAgent(
    name="parallel_analysis",
    sub_agents=[topic_agent, practice_agent, schedule_agent],
)

study_plan_writer = LlmAgent(
    name="study_plan_writer", model=MODEL,
    description="Combines specialist analyses into a complete plan.",
    instruction="""Student requirements:\n{student_requirements}
Topic analysis:\n{topic_analysis}
Practice recommendations:\n{practice_plan}
Schedule framework:\n{schedule_plan}

Create the complete personalized day-wise study plan. Include topics,
time allocations, study focus, practice, revision, and mock-test/final
preparation. Cover every topic and respect the number of days and the
daily study-time limit. Focus the last day mainly on revision.""",
    output_key="draft_study_plan",
)

review_agent = LlmAgent(
    name="review_agent", model=MODEL,
    description="Checks the study plan against requirements.",
    instruction="""Student requirements:\n{student_requirements}
Current study plan:\n{draft_study_plan}

Check topic coverage, available study time, sufficient practice,
revision and appropriate final-day preparation.
Begin with PLAN APPROVED if satisfied, otherwise NEEDS IMPROVEMENT.
Explain the reason briefly.""",
    output_key="review_feedback",
)

revision_writer = LlmAgent(
    name="study_plan_revision_writer", model=MODEL,
    description="Revises the plan after review.",
    instruction="""Student requirements:\n{student_requirements}
Current plan:\n{draft_study_plan}
Review feedback:\n{review_feedback}

Improve the plan only where necessary. Cover all topics, respect hours,
include practice/revision, consider mock tests and keep the final day
focused on exam preparation. If approved, preserve the current plan.
Return the entire plan.""",
    output_key="draft_study_plan",
)

# The workshop's original 2-cycle limit is preserved. Early-stop
# escalation could reduce model calls in a future optimization pass.
review_loop = LoopAgent(
    name="review_loop", sub_agents=[review_agent, revision_writer],
    max_iterations=2,
)

final_plan_agent = LlmAgent(
    name="final_plan_agent", model=MODEL,
    description="Presents the complete student-friendly study plan.",
    instruction="""Student requirements:\n{student_requirements}
Final reviewed plan:\n{draft_study_plan}

Present the final personalized plan clearly with exactly the number
of days in the student's requirements (NOT always ten days). For each
day include topic, time allocation, study focus, practice and revision.
Include mock test/final preparation where appropriate. Do not mention
internal agent implementation or state variables. Output the plan.""",
    output_key="final_study_plan",
)

root_agent = SequentialAgent(
    name="smartstudy_multi_agent",
    description="A study planner using sequential, parallel and review-loop agents.",
    sub_agents=[
        coordinator_agent,
        planning_agent,
        parallel_analysis,
        study_plan_writer,
        review_loop,
        final_plan_agent,
    ],
)
