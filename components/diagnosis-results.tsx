"use client"

import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { Badge } from "@/components/ui/badge"
import { AlertTriangle, CheckCircle, Activity, Pill, FileText, AlertCircle } from "lucide-react"

interface DiagnosisResultsProps {
  result: any
  onNewDiagnosis: () => void
}

export default function DiagnosisResults({ result, onNewDiagnosis }: DiagnosisResultsProps) {
  const getConfidenceClass = (confidence: number) => {
    if (confidence >= 70) return "confidence-high"
    if (confidence >= 50) return "confidence-medium"
    return "confidence-low"
  }

  const getSeverityClass = (severity: string) => {
    if (severity === "High" || severity === "Critical") return "severity-high"
    if (severity === "Moderate") return "severity-moderate"
    return "severity-low"
  }

  return (
    <div className="space-y-6 max-w-5xl mx-auto">
      {/* Referral Alert */}
      {result.referral_needed && (
        <Alert className="bg-red-50 border-red-300 border-2">
          <AlertTriangle className="w-6 h-6 text-red-600" />
          <AlertDescription className="text-red-900">
            <strong className="text-lg">Specialist Referral Required</strong>
            <p className="mt-2">{result.referral_reason}</p>
          </AlertDescription>
        </Alert>
      )}

      {/* Differential Diagnoses */}
      <Card className="medical-card">
        <CardHeader>
          <CardTitle className="text-2xl flex items-center gap-2">
            <Activity className="w-6 h-6 text-[var(--color-primary)]" />
            Differential Diagnoses
          </CardTitle>
          <CardDescription>AI-powered analysis results ranked by confidence</CardDescription>
        </CardHeader>
        <CardContent>
          {result.differential_diagnoses?.length > 0 ? (
            <div className="space-y-4">
              {result.differential_diagnoses.map((diagnosis: any, index: number) => (
                <div
                  key={index}
                  className={`p-4 rounded-lg border-2 ${index === 0 ? "border-[var(--color-primary)] bg-blue-50" : "border-[var(--color-border)]"}`}
                >
                  <div className="flex items-start justify-between mb-2">
                    <div className="flex-1">
                      <div className="flex items-center gap-3 mb-2">
                        <span className="text-2xl font-bold text-[var(--color-text-secondary)]">#{index + 1}</span>
                        <h3 className="text-xl font-bold">{diagnosis.disease}</h3>
                        <Badge className={getSeverityClass(diagnosis.severity)}>{diagnosis.severity} Severity</Badge>
                      </div>
                      <div className="flex items-center gap-4 text-sm">
                        <span className={getConfidenceClass(diagnosis.confidence)}>
                          Confidence: {diagnosis.confidence}%
                        </span>
                        {diagnosis.requires_specialist && <Badge variant="destructive">Requires Specialist</Badge>}
                      </div>
                    </div>
                    <div className="w-24 h-24">
                      <svg className="transform -rotate-90" width="96" height="96">
                        <circle cx="48" cy="48" r="40" stroke="#e2e8f0" strokeWidth="8" fill="none" />
                        <circle
                          cx="48"
                          cy="48"
                          r="40"
                          stroke={
                            diagnosis.confidence >= 70 ? "#10b981" : diagnosis.confidence >= 50 ? "#f59e0b" : "#94a3b8"
                          }
                          strokeWidth="8"
                          fill="none"
                          strokeDasharray={`${(diagnosis.confidence / 100) * 251.2} 251.2`}
                          strokeLinecap="round"
                        />
                        <text
                          x="48"
                          y="48"
                          textAnchor="middle"
                          dy=".3em"
                          className="text-lg font-bold"
                          transform="rotate(90 48 48)"
                          fill="currentColor"
                        >
                          {diagnosis.confidence}%
                        </text>
                      </svg>
                    </div>
                  </div>
                  {diagnosis.matched_symptoms?.length > 0 && (
                    <div className="mt-3">
                      <p className="text-sm font-semibold text-[var(--color-text-secondary)] mb-1">Matched Symptoms:</p>
                      <div className="flex flex-wrap gap-2">
                        {diagnosis.matched_symptoms.map((symptom: string, idx: number) => (
                          <Badge key={idx} variant="secondary">
                            {symptom}
                          </Badge>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              ))}
            </div>
          ) : (
            <Alert>
              <AlertCircle className="w-5 h-5" />
              <AlertDescription>No diagnoses could be determined. Please consult a specialist.</AlertDescription>
            </Alert>
          )}
        </CardContent>
      </Card>

      {/* Treatment Protocol */}
      {result.recommended_treatment && (
        <Card className="medical-card">
          <CardHeader>
            <CardTitle className="text-2xl flex items-center gap-2">
              <Pill className="w-6 h-6 text-[var(--color-success)]" />
              Recommended Treatment Protocol
            </CardTitle>
            <CardDescription>Based on India's healthcare guidelines</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            {result.recommended_treatment.medications && (
              <div>
                <h4 className="font-semibold text-lg mb-3">Medications</h4>
                <div className="space-y-3">
                  {result.recommended_treatment.medications.map((med: any, index: number) => (
                    <div
                      key={index}
                      className="p-3 bg-[var(--color-surface)] rounded-lg border border-[var(--color-border)]"
                    >
                      <p className="font-semibold text-[var(--color-primary)]">{med.name}</p>
                      <div className="mt-1 space-y-1 text-sm text-[var(--color-text-secondary)]">
                        {med.dosage && (
                          <p>
                            <strong>Dosage:</strong> {med.dosage}
                          </p>
                        )}
                        {med.frequency && (
                          <p>
                            <strong>Frequency:</strong> {med.frequency}
                          </p>
                        )}
                        {med.duration && (
                          <p>
                            <strong>Duration:</strong> {med.duration}
                          </p>
                        )}
                        {med.purpose && (
                          <p>
                            <strong>Purpose:</strong> {med.purpose}
                          </p>
                        )}
                        {med.note && (
                          <p className="text-[var(--color-warning)]">
                            <strong>Note:</strong> {med.note}
                          </p>
                        )}
                        {med.dosage_note && (
                          <p className="text-[var(--color-warning)]">
                            <strong>Note:</strong> {med.dosage_note}
                          </p>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {result.recommended_treatment.avoid && (
              <Alert className="bg-red-50 border-red-200">
                <AlertTriangle className="w-5 h-5 text-red-600" />
                <AlertDescription className="text-red-900">
                  <strong>Avoid:</strong>{" "}
                  {Array.isArray(result.recommended_treatment.avoid)
                    ? result.recommended_treatment.avoid.join(", ")
                    : result.recommended_treatment.avoid}
                </AlertDescription>
              </Alert>
            )}

            <div className="grid md:grid-cols-2 gap-4 mt-4">
              {result.recommended_treatment.rest && (
                <div className="p-3 bg-blue-50 rounded-lg">
                  <p className="font-semibold text-[var(--color-primary)]">Rest Required</p>
                  <p className="text-sm text-[var(--color-text-secondary)]">Patient should rest adequately</p>
                </div>
              )}

              {result.recommended_treatment.hydration && (
                <div className="p-3 bg-blue-50 rounded-lg">
                  <p className="font-semibold text-[var(--color-primary)]">Hydration</p>
                  <p className="text-sm text-[var(--color-text-secondary)]">{result.recommended_treatment.hydration}</p>
                </div>
              )}

              {result.recommended_treatment.diet && (
                <div className="p-3 bg-blue-50 rounded-lg">
                  <p className="font-semibold text-[var(--color-primary)]">Diet</p>
                  <p className="text-sm text-[var(--color-text-secondary)]">{result.recommended_treatment.diet}</p>
                </div>
              )}

              {result.recommended_treatment.follow_up && (
                <div className="p-3 bg-blue-50 rounded-lg">
                  <p className="font-semibold text-[var(--color-primary)]">Follow-up</p>
                  <p className="text-sm text-[var(--color-text-secondary)]">{result.recommended_treatment.follow_up}</p>
                </div>
              )}
            </div>

            {result.recommended_treatment.monitoring && (
              <Alert className="bg-yellow-50 border-yellow-200">
                <FileText className="w-5 h-5 text-yellow-600" />
                <AlertDescription className="text-yellow-900">
                  <strong>Monitoring Required:</strong> {result.recommended_treatment.monitoring}
                </AlertDescription>
              </Alert>
            )}
          </CardContent>
        </Card>
      )}

      {/* Success Message */}
      <Alert className="bg-green-50 border-green-200">
        <CheckCircle className="w-5 h-5 text-green-600" />
        <AlertDescription className="text-green-900">
          <strong>Consultation Saved:</strong> Consultation ID #{result.consultation_id} has been recorded in the
          system.
        </AlertDescription>
      </Alert>

      {/* Action Buttons */}
      <div className="flex gap-4">
        <Button
          onClick={onNewDiagnosis}
          className="flex-1 bg-[var(--color-primary)] hover:bg-[var(--color-primary-dark)]"
        >
          New Diagnosis
        </Button>
        <Button variant="outline" onClick={() => window.print()} className="flex-1">
          Print Report
        </Button>
      </div>
    </div>
  )
}
