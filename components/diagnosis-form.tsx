"use client"

import type React from "react"
import { useState, useEffect } from "react"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { Badge } from "@/components/ui/badge"
import { AlertCircle, Plus, X, Stethoscope } from "lucide-react"
import type { Language } from "@/lib/translations"
import { getTranslation } from "@/lib/translations"

import { Select, SelectTrigger, SelectContent, SelectItem, SelectValue } from "@/components/ui/select"

interface DiagnosisFormProps {
  initialPatientId?: string
  onDiagnosisComplete: (result: any) => void
  language?: Language
}

export default function DiagnosisForm({
  initialPatientId,
  onDiagnosisComplete,
  language = "english",
}: DiagnosisFormProps) {
  const [patientId, setPatientId] = useState(initialPatientId || "")
  const [symptoms, setSymptoms] = useState<string[]>([])
  const [currentSymptom, setCurrentSymptom] = useState("")
  const [vitalSigns, setVitalSigns] = useState({
    temperature: "",
    bp_systolic: "",
    bp_diastolic: "",
    heart_rate: "",
    respiratory_rate: "",
    oxygen_saturation: "",
  })
  const [healthcareWorker, setHealthcareWorker] = useState("")
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState("")
  const [patientInfo, setPatientInfo] = useState<any>(null)

  const t = (key: keyof typeof import("@/lib/translations").translations.english) =>
    getTranslation(language, key)

  useEffect(() => {
    if (!initialPatientId && typeof window !== "undefined") {
      const savedPatientId = localStorage.getItem("lastPatientId")
      if (savedPatientId) {
        setPatientId(savedPatientId)
        fetchPatientInfo(savedPatientId)
      }
    } else if (initialPatientId) {
      fetchPatientInfo(initialPatientId)
    }
  }, [initialPatientId])

  const fetchPatientInfo = async (id: string) => {
    try {
      const response = await fetch(`http://localhost:8000/patients/${id}`)
      if (response.ok) {
        const data = await response.json()
        setPatientInfo(data)
        setError("")
      } else {
        setError("Patient not found. Please check the Patient ID.")
        setPatientInfo(null)
      }
    } catch (err) {
      console.log("[v0] Error fetching patient:", err)
      setError("Error fetching patient information")
      setPatientInfo(null)
    }
  }

  const addSymptom = () => {
    if (currentSymptom.trim() && !symptoms.includes(currentSymptom.trim())) {
      setSymptoms([...symptoms, currentSymptom.trim()])
      setCurrentSymptom("")
    }
  }

  const removeSymptom = (symptom: string) => {
    setSymptoms(symptoms.filter((s) => s !== symptom))
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()

    if (symptoms.length === 0) {
      setError("Please add at least one symptom")
      return
    }

    setLoading(true)
    setError("")

    try {
      const response = await fetch("http://localhost:8000/diagnose", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          patient_id: patientId,
          symptoms,
          vital_signs: {
            temperature: vitalSigns.temperature ? Number.parseFloat(vitalSigns.temperature) : null,
            bp_systolic: vitalSigns.bp_systolic ? Number.parseInt(vitalSigns.bp_systolic) : null,
            bp_diastolic: vitalSigns.bp_diastolic ? Number.parseInt(vitalSigns.bp_diastolic) : null,
            heart_rate: vitalSigns.heart_rate ? Number.parseInt(vitalSigns.heart_rate) : null,
            respiratory_rate: vitalSigns.respiratory_rate ? Number.parseInt(vitalSigns.respiratory_rate) : null,
            oxygen_saturation: vitalSigns.oxygen_saturation ? Number.parseFloat(vitalSigns.oxygen_saturation) : null,
          },
          healthcare_worker: healthcareWorker,
          language: language,
        }),
      })

      const data = await response.json()

      if (!response.ok) throw new Error(data.detail || "Diagnosis failed")

      onDiagnosisComplete(data)
    } catch (err: any) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6 max-w-4xl mx-auto">
      <Card className="medical-card">
        <CardHeader>
          <CardTitle className="text-2xl flex items-center gap-2">
            <Stethoscope className="w-6 h-6 text-primary" />
            {t("medicalDiagnosis")}
          </CardTitle>
          <CardDescription>{t("medicalDiagnosisDesc")}</CardDescription>
        </CardHeader>

        <CardContent>
          <form onSubmit={handleSubmit} className="space-y-6">

            {/* PATIENT ID */}
            <div className="space-y-2">
              <Label htmlFor="patientId">{t("patientId")} *</Label>
              <div className="flex gap-2">
                <Input
                  id="patientId"
                  required
                  value={patientId}
                  onChange={(e) => setPatientId(e.target.value)}
                  placeholder={t("patientIdPlaceholder")}
                  className="border-border"
                />
                <Button
                  type="button"
                  onClick={() => fetchPatientInfo(patientId)}
                  variant="outline"
                  disabled={!patientId}
                >
                  {t("verify")}
                </Button>
              </div>
            </div>

            {/* PATIENT INFO */}
            {patientInfo && (
              <Alert className="bg-blue-50 border-blue-200 dark:bg-blue-950 dark:border-blue-800">
                <AlertDescription className="text-blue-900 dark:text-blue-200">
                  <strong>{t("patient")}:</strong> {patientInfo.name} ({patientInfo.age}y, {patientInfo.gender})
                  {patientInfo.allergies?.length > 0 && (
                    <span className="ml-4 text-red-600 dark:text-red-400">
                      <strong>{t("allergies")}:</strong> {patientInfo.allergies.join(", ")}
                    </span>
                  )}
                </AlertDescription>
              </Alert>
            )}

            {/* ⭐ UPDATED SYMPTOMS SECTION (ONLY CHANGE YOU REQUESTED) */}
            <div className="space-y-2">
              <Label htmlFor="symptoms">{t("symptoms")} *</Label>

              <div className="flex gap-2">
                <Select onValueChange={(value) => setCurrentSymptom(value)}>
                  <SelectTrigger className="border-border">
                    <SelectValue placeholder={t("symptomsPlaceholder")} />
                  </SelectTrigger>

                  <SelectContent>
                    {[
                      "fever",
                      "chills",
                      "headache",
                      "sweating",
                      "fatigue",
                      "nausea",
                      "vomiting",
                      "joint pain",
                      "muscle pain",
                      "cough",
                      "cold",
                      "sore throat",
                      "breathlessness",
                      "chest pain",
                      "diarrhea",
                      "constipation",
                      "abdominal pain",
                      "body ache"
                    ].map((symptom) => (
                      <SelectItem key={symptom} value={symptom}>
                        {symptom}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>

                <Button type="button" onClick={addSymptom} variant="outline">
                  <Plus className="w-4 h-4 mr-1" /> {t("add")}
                </Button>
              </div>

              {symptoms.length > 0 && (
                <div className="flex flex-wrap gap-2 mt-2">
                  {symptoms.map((symptom) => (
                    <Badge key={symptom} variant="secondary" className="px-3 py-1">
                      {symptom}
                      <button
                        type="button"
                        onClick={() => removeSymptom(symptom)}
                        className="ml-2 hover:text-red-600"
                      >
                        <X className="w-3 h-3" />
                      </button>
                    </Badge>
                  ))}
                </div>
              )}
            </div>

            {/* VITAL SIGNS (unchanged) */}
            <div className="space-y-4">
              <h3 className="font-semibold text-lg">{t("vitalSigns")}</h3>
              <div className="grid md:grid-cols-3 gap-4">

                <div className="space-y-2">
                  <Label htmlFor="temperature">{t("temperature")}</Label>
                  <Input
                    id="temperature"
                    type="number"
                    step="0.1"
                    value={vitalSigns.temperature}
                    onChange={(e) => setVitalSigns({ ...vitalSigns, temperature: e.target.value })}
                    placeholder="98.6"
                    className="border-border"
                  />
                </div>

                <div className="space-y-2">
                  <Label htmlFor="bp_systolic">{t("bpSystolic")}</Label>
                  <Input
                    id="bp_systolic"
                    type="number"
                    value={vitalSigns.bp_systolic}
                    onChange={(e) => setVitalSigns({ ...vitalSigns, bp_systolic: e.target.value })}
                    placeholder="120"
                    className="border-border"
                  />
                </div>

                <div className="space-y-2">
                  <Label htmlFor="bp_diastolic">{t("bpDiastolic")}</Label>
                  <Input
                    id="bp_diastolic"
                    type="number"
                    value={vitalSigns.bp_diastolic}
                    onChange={(e) => setVitalSigns({ ...vitalSigns, bp_diastolic: e.target.value })}
                    placeholder="80"
                    className="border-border"
                  />
                </div>

                <div className="space-y-2">
                  <Label htmlFor="heart_rate">{t("heartRate")}</Label>
                  <Input
                    id="heart_rate"
                    type="number"
                    value={vitalSigns.heart_rate}
                    onChange={(e) => setVitalSigns({ ...vitalSigns, heart_rate: e.target.value })}
                    placeholder="72"
                    className="border-border"
                  />
                </div>

                <div className="space-y-2">
                  <Label htmlFor="respiratory_rate">{t("respiratoryRate")}</Label>
                  <Input
                    id="respiratory_rate"
                    type="number"
                    value={vitalSigns.respiratory_rate}
                    onChange={(e) => setVitalSigns({ ...vitalSigns, respiratory_rate: e.target.value })}
                    placeholder="16"
                    className="border-border"
                  />
                </div>

                <div className="space-y-2">
                  <Label htmlFor="oxygen_saturation">{t("oxygenSaturation")}</Label>
                  <Input
                    id="oxygen_saturation"
                    type="number"
                    step="0.1"
                    value={vitalSigns.oxygen_saturation}
                    onChange={(e) => setVitalSigns({ ...vitalSigns, oxygen_saturation: e.target.value })}
                    placeholder="98"
                    className="border-border"
                  />
                </div>
              </div>
            </div>

            {/* HEALTHCARE WORKER */}
            <div className="space-y-2">
              <Label htmlFor="healthcareWorker">{t("healthcareWorker")}</Label>
              <Input
                id="healthcareWorker"
                value={healthcareWorker}
                onChange={(e) => setHealthcareWorker(e.target.value)}
                placeholder={t("healthcareWorkerPlaceholder")}
                className="border-border"
              />
            </div>

            {error && (
              <Alert className="bg-red-50 border-red-200">
                <AlertCircle className="w-5 h-5 text-red-600" />
                <AlertDescription className="text-red-800">{error}</AlertDescription>
              </Alert>
            )}

            <Button
              type="submit"
              disabled={loading || !patientId || symptoms.length === 0}
              className="w-full bg-emerald-600 hover:bg-emerald-700 text-white text-lg py-6"
            >
              {loading ? t("analyzing") : t("generateDiagnosis")}
            </Button>
          </form>
        </CardContent>
      </Card>
    </div>
  )
}
