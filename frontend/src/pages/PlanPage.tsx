// "Mon plan" (Coach folder): the weekly plans accepted on the coach screen,
// this week and the next one. Ma semaine only shows today's session.
import PlanGoalCard from '../components/PlanGoalCard'
import PlanCalendar from '../components/PlanCalendar'
import WeekPlanSection from '../components/WeekPlanSection'

export default function PlanPage() {
  return (
    <>
      <h1>Mon plan</h1>
      <p className="subtitle">Ton calendrier et les semaines acceptées</p>
      <PlanGoalCard />
      <PlanCalendar />
      <WeekPlanSection />
    </>
  )
}
