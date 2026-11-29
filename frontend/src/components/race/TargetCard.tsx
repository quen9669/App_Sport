// The race being prepared: edit it, pace plan and feasibility.
import { useState } from 'react'
import { type Race, type RaceForm, type RaceTarget, type RaceTargetInput } from '../../api/race'
import { formatKm } from '../../utils/activity'
import { RACE_BOUNDS, rangeError } from '../../utils/bounds'
import { formatNumber, formatShortDate, todayIso } from '../../utils/format'
import {
  FEASIBILITY_LABELS,
  formatPace,
  formatRaceTime,
  parseRaceTime,
  RACE_DISTANCES,
  vdotText,
} from '../../utils/race'

interface Draft {
  name: string
  distance: string // metres of a standard distance, or "other"
  otherKm: string
  date: string
  time: string // "50:00", may be empty
  gain: string // metres of climbing, "0" = flat
}

function draftOf(target: RaceTarget | null): Draft {
  if (!target) {
    return { name: '', distance: '10000', otherKm: '', date: '', time: '', gain: '0' }
  }
  const standard = RACE_DISTANCES.find((d) => d.meters === target.distance_m)
  return {
    name: target.name,
    distance: standard ? String(standard.meters) : 'other',
    otherKm: standard ? '' : String(target.distance_m / 1000),
    date: target.race_date,
    time: target.target_time_s === null ? '' : formatRaceTime(target.target_time_s),
    gain: String(target.elevation_gain_m),
  }
}

/** The draft as the backend expects it, or a French error message. */
function inputOf(draft: Draft): RaceTargetInput | string {
  const km = draft.distance === 'other' ? Number(draft.otherKm) : Number(draft.distance) / 1000
  const distanceError = rangeError(km, RACE_BOUNDS.distance_km, 'km')
  if (distanceError) return `Distance : ${distanceError.toLowerCase()}`
  if (!draft.date) return 'Choisis la date de la course.'
  const gain = Number(draft.gain || '0')
  const gainError = rangeError(gain, RACE_BOUNDS.elevation_gain_m, 'm')
  if (gainError) return `Dénivelé : ${gainError.toLowerCase()}`
  let time: number | null = null
  if (draft.time.trim()) {
    time = parseRaceTime(draft.time)
    if (time === null) return 'Temps visé : écris-le comme 50:00 ou 1:45:00.'
    if (rangeError(time, RACE_BOUNDS.target_time_s)) return 'Temps visé : entre 2:00 et 24:00:00.'
  }
  return {
    name: draft.name.trim(),
    distance_m: km * 1000,
    race_date: draft.date,
    target_time_s: time,
    elevation_gain_m: gain,
  }
}

export function TargetCard({
  race,
  onSave,
  onDelete,
}: {
  race: Race
  onSave: (target: RaceTargetInput) => Promise<boolean>
  onDelete: () => Promise<boolean>
}) {
  const [draft, setDraft] = useState<Draft>(() => draftOf(race.target))
  const [problem, setProblem] = useState<string | null>(null)
  const set = (field: keyof Draft) => (event: { target: { value: string } }) =>
    setDraft({ ...draft, [field]: event.target.value })

  async function submit(event: React.FormEvent) {
    event.preventDefault()
    const input = inputOf(draft)
    if (typeof input === 'string') {
      setProblem(input)
      return
    }
    setProblem(null)
    await onSave(input)
  }

  async function remove() {
    if (await onDelete()) setDraft(draftOf(null))
  }

  return (
    <section className="card" aria-labelledby="target-title">
      <h2 id="target-title">Ma course</h2>
      {race.target && <TargetResult target={race.target} form={race.form} />}
      <form className="form" aria-label="Préparer une course" onSubmit={submit} noValidate>
        <label>
          Nom (facultatif)
          <input value={draft.name} maxLength={120} onChange={set('name')} />
        </label>
        <label>
          Distance
          <select value={draft.distance} onChange={set('distance')}>
            {RACE_DISTANCES.map((d) => (
              <option key={d.meters} value={d.meters}>
                {d.label}
              </option>
            ))}
            <option value="other">Autre distance</option>
          </select>
        </label>
        {draft.distance === 'other' && (
          <label>
            Distance (km)
            <input
              type="number"
              inputMode="decimal"
              step="0.1"
              value={draft.otherKm}
              onChange={set('otherKm')}
            />
          </label>
        )}
        <label>
          Date
          <input type="date" min={todayIso()} value={draft.date} onChange={set('date')} />
        </label>
        <label>
          Temps visé (facultatif, ex. 50:00)
          <input
            inputMode="numeric"
            placeholder="50:00"
            value={draft.time}
            onChange={set('time')}
          />
        </label>
        <label>
          Dénivelé positif (m, 0 = plat)
          <input
            type="number"
            inputMode="numeric"
            min={0}
            value={draft.gain}
            onChange={set('gain')}
          />
        </label>
        {problem && (
          <p className="field-error" role="alert">
            {problem}
          </p>
        )}
        <div className="actions">
          <button type="submit" className="button">
            Enregistrer
          </button>
          {race.target && (
            <button type="button" className="secondary" onClick={remove}>
              Supprimer la course
            </button>
          )}
        </div>
      </form>
    </section>
  )
}

const weeksText = (days: number) => {
  if (days < 0) return 'La course est passée.'
  if (days === 0) return 'C’est aujourd’hui !'
  if (days < 14) return `Dans ${days} jour${days > 1 ? 's' : ''}.`
  return `Dans ${Math.floor(days / 7)} semaines (${days} jours).`
}

function TargetResult({ target, form }: { target: RaceTarget; form: RaceForm }) {
  const title = target.name || `${formatKm(target.distance_m)}`
  return (
    <div aria-label="Plan de course" role="group">
      <p>
        <strong>{title}</strong>, le {formatShortDate(target.race_date)}{' '}
        {target.race_date.slice(0, 4)}. {weeksText(target.days_left)}
      </p>
      <FeasibilityText target={target} form={form} />
      {target.pace_plan && (
        <>
          <p>
            Allure moyenne :{' '}
            <strong>{formatPace(target.pace_plan.average_pace_s_per_km)} /km</strong> pour{' '}
            {formatRaceTime(target.pace_plan.target_time_s)}
            {target.pace_plan.hill_allowance_s > 0 &&
              `, dont environ ${formatRaceTime(target.pace_plan.hill_allowance_s)} pour le dénivelé`}
            . Pars un peu plus lentement (1 %) puis accélère sur la seconde moitié.
          </p>
          <div className="table-scroll">
            <table className="activity-table" aria-label="Passages au kilomètre">
              <thead>
                <tr>
                  <th className="num">Km</th>
                  <th className="num">Allure</th>
                  <th className="num">Passage</th>
                </tr>
              </thead>
              <tbody>
                {target.pace_plan.splits.map((split) => (
                  <tr key={split.km}>
                    <td className="num">{formatNumber(split.km, 2)}</td>
                    <td className="num">{formatPace(split.pace_s_per_km)}</td>
                    <td className="num">{formatRaceTime(split.elapsed_s)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
    </div>
  )
}

function FeasibilityText({ target, form }: { target: RaceTarget; form: RaceForm }) {
  if (target.predicted_s === null) {
    return <p className="hint">Prédiction indisponible tant que ta forme n’est pas estimée.</p>
  }
  const predicted = `Prédiction actuelle : ${formatRaceTime(target.predicted_s)}.`
  if (!target.feasibility || target.required_vdot === null || form.vdot === null) {
    return <p>{predicted}</p>
  }
  const { verdict, gap_s } = target.feasibility
  const needs = `Ton objectif demande un VDOT de ${vdotText(target.required_vdot)}, tu es à ${vdotText(form.vdot)}.`
  const explanation = {
    realistic: 'Il est dans tes cordes aujourd’hui : garde la régularité.',
    ambitious: `Il faut gagner environ ${formatRaceTime(-gap_s)} : c’est dans le haut de ta fourchette, jouable avec une bonne préparation.`,
    unlikely: `Il faut gagner environ ${formatRaceTime(-gap_s)} : au-delà de ta fourchette actuelle. Possible si ta forme progresse d’ici là, sinon vise un temps intermédiaire.`,
  }[verdict]
  return (
    <p>
      <span className={`badge feasibility--${verdict}`}>{FEASIBILITY_LABELS[verdict]}</span>{' '}
      {predicted} {needs} {explanation}
    </p>
  )
}

// --- The runs behind the estimate ------------------------------------------------------
