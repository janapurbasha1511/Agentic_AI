"""
Lab 6: Placement Preparation Crew (CrewAI role-based agents)
Course: BDA403-6N Agentic AI | Class: 6BDA | Unit 3
Name: Purbasha Jana | Registration number: 24215219

A crew of agents reads a Data Analyst job description and builds a
2-week placement plan for Riya, a final-year student.

Run:
    python lab6_crew.py --process sequential      (Task 3)
    python lab6_crew.py --process hierarchical    (Task 4)

Needs Ollama running locally with the model pulled:  ollama pull llama3.2
"""

import argparse                      # reads the --process flag from the command line
import os                            # used to change the working folder
import time                          # measures how long each run takes
from datetime import datetime        # timestamps for the callback output
from pathlib import Path             # builds file paths that work on any OS

from crewai import LLM, Agent, Crew, Process, Task   # the CrewAI building blocks

# ---------------------------------------------------------------------------
# Setup: run from this file's folder so the relative output paths land in Lab6/outputs
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent   # folder that holds this script
os.chdir(BASE_DIR)                           # CrewAI saves output files relative to the current folder
Path("outputs").mkdir(exist_ok=True)         # make sure outputs/ exists before the crew writes to it

# One local model shared by every agent (free, no API key)
llm = LLM(
    model="ollama/llama3.2",                 # "ollama/" tells CrewAI (through LiteLLM) to use Ollama
    base_url="http://localhost:11434",       # default address of the local Ollama server
    temperature=0.3,                         # low temperature keeps the small model focused
)

# ---------------------------------------------------------------------------
# Inputs passed to crew.kickoff(): they fill the {job_post} and {profile} placeholders
# ---------------------------------------------------------------------------
JOB_POST = """Data Analyst (Fresher) - Retail Analytics, Bengaluru.
Responsibilities: clean and analyse sales data, write SQL queries to pull reports,
build dashboards in Power BI or Tableau, run basic statistical checks (averages,
trends, A/B test results) and present findings to business teams.
Requirements: strong SQL (joins, group by, window functions), advanced Excel
(pivot tables, VLOOKUP/XLOOKUP), Python with pandas, one BI tool (Power BI or
Tableau), basic statistics, clear communication."""

PROFILE = """Riya, final-year student. Knows Python basics (loops, functions, lists),
SQL basics (SELECT, WHERE, ORDER BY) and Excel (formulas, simple charts).
Has not used pandas, window functions, pivot tables, Power BI or Tableau.
Can study about 3 hours a day."""

# ---------------------------------------------------------------------------
# Task 5: observability callbacks
# ---------------------------------------------------------------------------
def make_step_logger(agent_name):
    """Return a step_callback that prints which agent finished which step."""
    step_count = {"n": 0}                                # counter kept inside the closure

    def log_step(step):
        step_count["n"] += 1                             # one more step done by this agent
        step_type = type(step).__name__                  # AgentAction (used a tool) or AgentFinish (final answer)
        tool = getattr(step, "tool", None)               # name of the tool, if the step used one
        extra = f" -> tool: {tool}" if tool else ""      # only show the tool when there is one
        print(f"[STEP {datetime.now():%H:%M:%S}] {agent_name} finished step "
              f"{step_count['n']} ({step_type}){extra}")

    return log_step


def task_done(output):
    """task_callback: runs after every task, prints who finished it and a short preview."""
    preview = output.raw[:80].replace("\n", " ")         # first 80 characters of the answer
    print(f"\n[TASK DONE {datetime.now():%H:%M:%S}] Agent: {output.agent} | "
          f"Task: {output.description[:50]}... | Output: {preview}...\n")


# ---------------------------------------------------------------------------
# Task 1: three role-based agents
# ---------------------------------------------------------------------------
def build_agents():
    """Create the three worker agents, each with role, goal, backstory and the local llm."""
    job_market_analyst = Agent(
        role="Job Market Analyst",
        goal="Pick out the 5 most important skills from a job description",
        backstory=("You have screened thousands of analytics job posts for a campus "
                   "placement cell and can tell which skills employers really test for."),
        llm=llm,                                         # local llama3.2
        allow_delegation=False,                          # does its own work, never hands it off
        verbose=True,                                    # prints its reasoning in the terminal
        step_callback=make_step_logger("Job Market Analyst"),
    )

    skill_gap_advisor = Agent(
        role="Skill Gap Advisor",
        goal="Compare the required skills with a student's profile and rank the gaps by priority",
        backstory=("You are a career mentor who helps students see exactly what they "
                   "still need to learn, most important first."),
        llm=llm,
        allow_delegation=False,
        verbose=True,
        step_callback=make_step_logger("Skill Gap Advisor"),
    )

    study_plan_coach = Agent(
        role="Study Plan Coach",
        goal="Turn a list of skill gaps into a realistic day-wise 2-week study plan",
        backstory=("You coach final-year students before placements and build short, "
                   "practical plans with one clear goal per day."),
        llm=llm,
        allow_delegation=False,
        verbose=True,
        step_callback=make_step_logger("Study Plan Coach"),
    )

    return job_market_analyst, skill_gap_advisor, study_plan_coach


def build_manager():
    """Task 4: the Placement Officer manages the crew in the hierarchical run."""
    return Agent(
        role="Placement Officer",
        goal=("Get a correct 2-week placement plan for the student by giving each "
              "task to the right team member and checking their work"),
        backstory=("You run the college placement cell. You lead a Job Market Analyst, "
                   "a Skill Gap Advisor and a Study Plan Coach, and you assign work "
                   "instead of doing it yourself."),
        llm=llm,
        allow_delegation=True,                           # a manager must be able to delegate
        verbose=True,
        max_iter=8,                                      # stops a small model from looping forever
        step_callback=make_step_logger("Placement Officer"),
    )


# ---------------------------------------------------------------------------
# Task 2: one task per agent, chained with context
# ---------------------------------------------------------------------------
def build_tasks(analyst, advisor, coach, hierarchical, plan_file):
    """Create the three tasks. In hierarchical mode tasks get no fixed agent,
    so the manager decides who does each one."""
    skills_task = Task(
        name="extract_skills",                           # short name shown in crew_log.txt
        description=("Read this job description and list the 5 most important skills "
                     "it asks for.\nJob description:\n{job_post}"),
        expected_output="A numbered list of exactly 5 skills, each with one line on why it matters.",
        agent=None if hierarchical else analyst,         # manager assigns it in hierarchical mode
    )

    gap_task = Task(
        name="find_skill_gaps",
        description=("Compare the 5 skills from the previous step with this student "
                     "profile and list her skill gaps.\nProfile:\n{profile}"),
        expected_output=("A table of gaps with columns Skill | Current level | Priority "
                         "(High/Medium/Low), highest priority first."),
        agent=None if hierarchical else advisor,
        context=[skills_task],                           # receives the Job Market Analyst's output
    )

    plan_task = Task(
        name="build_study_plan",
        description=("Using the skill gaps, write a day-wise 2-week (14 day) study plan "
                     "for the student. She has about 3 hours a day."),
        expected_output=("A markdown plan with Day 1 to Day 14, each with a topic, one "
                         "practice task and one free resource. End with 3 interview tips."),
        agent=None if hierarchical else coach,
        context=[gap_task],                              # receives the Skill Gap Advisor's output
        output_file=plan_file,                           # final plan is saved here
    )

    return [skills_task, gap_task, plan_task]


# ---------------------------------------------------------------------------
# Tasks 3 and 4: build and run the crew
# ---------------------------------------------------------------------------
def run(process_name):
    hierarchical = process_name == "hierarchical"        # True for Task 4, False for Task 3
    suffix = "_hierarchical" if hierarchical else ""     # keeps the two runs' files apart
    plan_file = f"outputs/riya_plan{suffix}.md"          # sequential run -> outputs/riya_plan.md
    log_file = f"outputs/crew_log{suffix}.txt"           # sequential run -> outputs/crew_log.txt

    analyst, advisor, coach = build_agents()
    tasks = build_tasks(analyst, advisor, coach, hierarchical, plan_file)

    crew_settings = dict(
        agents=[analyst, advisor, coach],                # the manager is NOT in this list
        tasks=tasks,
        verbose=True,                                    # full trace in the terminal for screenshots
        output_log_file=log_file,                        # Task 5: every task's start and end is logged here
        task_callback=task_done,                         # Task 5: prints after each task
    )

    if hierarchical:
        crew_settings["process"] = Process.hierarchical  # the manager plans, assigns and reviews
        crew_settings["manager_agent"] = build_manager() # our own Placement Officer as the manager
    else:
        crew_settings["process"] = Process.sequential    # tasks run in order, output passed along

    crew = Crew(**crew_settings)

    print(f"\n=== Running {process_name} crew | {datetime.now():%Y-%m-%d %H:%M:%S} | "
          f"user: {os.getenv('USERNAME') or os.getenv('USER')} ===\n")
    start = time.perf_counter()                          # start the timer
    result = crew.kickoff(inputs={"job_post": JOB_POST, "profile": PROFILE})
    seconds = time.perf_counter() - start                # total run time

    print("\n=== FINAL PLAN ===\n")
    print(result.raw)
    print(f"\nSaved plan: {plan_file} | Log: {log_file}")
    print(f"Run time ({process_name}): {seconds:.1f} seconds")
    print(f"Usage metrics: {crew.usage_metrics}")        # Task 5: tokens and requests used
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Lab 6 placement preparation crew")
    parser.add_argument("--process", choices=["sequential", "hierarchical"],
                        default="sequential", help="which CrewAI process to run")
    args = parser.parse_args()
    run(args.process)
