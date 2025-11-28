"use client"

import { useState, useEffect } from "react"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Activity, UserPlus, Search, Database } from "lucide-react"
import PatientRegistration from "@/components/patient-registration"
import DiagnosisForm from "@/components/diagnosis-form"
import DiagnosisResults from "@/components/diagnosis-results"
import Statistics from "@/components/statistics"
import LanguageSelector from "@/components/language-selector"
import ThemeSelector from "@/components/theme-selector"
import type { Language } from "@/lib/translations"
import { getTranslation } from "@/lib/translations"

type View = "home" | "register" | "diagnose" | "statistics"

export default function Home() {
  const [currentView, setCurrentView] = useState<View>("home")
  const [diagnosisResult, setDiagnosisResult] = useState<any>(null)
  const [patientId, setPatientId] = useState<string>("")
  const [language, setLanguage] = useState<Language>("english")

  useEffect(() => {
    if (typeof window !== "undefined") {
      const savedPatientId = localStorage.getItem("lastPatientId")
      if (savedPatientId) {
        setPatientId(savedPatientId)
      }
    }
  }, [])

  const handlePatientRegistered = (id: string) => {
    setPatientId(id)
    if (typeof window !== "undefined") {
      localStorage.setItem("lastPatientId", id)
    }
    setCurrentView("diagnose")
  }

  const handleDiagnosisComplete = (result: any) => {
    setDiagnosisResult(result)
  }

  const t = (key: keyof typeof import("@/lib/translations").translations.english) => getTranslation(language, key)

  return (
    <div className="min-h-screen bg-background">
      <header className="bg-primary text-primary-foreground shadow-lg">
        <div className="max-w-7xl mx-auto px-4 py-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <Activity className="w-8 h-8" />
              <div>
                <h1 className="text-2xl font-bold">{t("appTitle")}</h1>
                <p className="text-sm opacity-90">{t("appSubtitle")}</p>
              </div>
            </div>
            <div className="text-right">
              <p className="text-sm opacity-90">{t("language")}</p>
              <p className="font-semibold">{language.charAt(0).toUpperCase() + language.slice(1)}</p>
            </div>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-4 py-8">
        <div className="mb-6 space-y-4">
          <LanguageSelector currentLanguage={language} onLanguageChange={setLanguage} />
          <ThemeSelector />
        </div>

        {currentView === "home" && (
          <div className="space-y-6">
            <Card className="medical-card border-2 border-primary">
              <CardHeader>
                <CardTitle className="text-3xl">{t("welcomeTitle")}</CardTitle>
                <CardDescription className="text-lg">{t("welcomeSubtitle")}</CardDescription>
              </CardHeader>
              <CardContent>
                <p className="text-muted-foreground leading-relaxed">{t("welcomeDescription")}</p>
              </CardContent>
            </Card>

            <div className="grid md:grid-cols-3 gap-6">
              <Card
                className="medical-card hover:shadow-md transition-shadow cursor-pointer border-2 hover:border-primary"
                onClick={() => setCurrentView("register")}
              >
                <CardHeader>
                  <UserPlus className="w-12 h-12 text-primary mb-2" />
                  <CardTitle>{t("registerPatient")}</CardTitle>
                  <CardDescription>{t("registerPatientDesc")}</CardDescription>
                </CardHeader>
                <CardContent>
                  <Button className="w-full bg-primary hover:opacity-90 text-primary-foreground">
                    {t("startRegistration")}
                  </Button>
                </CardContent>
              </Card>

              <Card
                className="medical-card hover:shadow-md transition-shadow cursor-pointer border-2 hover:border-primary"
                onClick={() => setCurrentView("diagnose")}
              >
                <CardHeader>
                  <Search className="w-12 h-12 text-emerald-600 dark:text-emerald-400 mb-2" />
                  <CardTitle>{t("startDiagnosis")}</CardTitle>
                  <CardDescription>{t("startDiagnosisDesc")}</CardDescription>
                </CardHeader>
                <CardContent>
                  <Button className="w-full bg-emerald-600 hover:bg-emerald-700 text-white">
                    {t("beginDiagnosis")}
                  </Button>
                </CardContent>
              </Card>

              <Card
                className="medical-card hover:shadow-md transition-shadow cursor-pointer border-2 hover:border-primary"
                onClick={() => setCurrentView("statistics")}
              >
                <CardHeader>
                  <Database className="w-12 h-12 text-blue-600 dark:text-blue-400 mb-2" />
                  <CardTitle>{t("viewStatistics")}</CardTitle>
                  <CardDescription>{t("viewStatisticsDesc")}</CardDescription>
                </CardHeader>
                <CardContent>
                  <Button className="w-full bg-blue-600 hover:bg-blue-700 text-white">{t("viewData")}</Button>
                </CardContent>
              </Card>
            </div>

            <Card className="medical-card">
              <CardHeader>
                <CardTitle>{t("keyFeatures")}</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="grid md:grid-cols-2 gap-6">
                  <div className="space-y-2">
                    <h3 className="font-semibold text-primary">{t("differentialDiagnosis")}</h3>
                    <p className="text-muted-foreground text-sm leading-relaxed">{t("differentialDiagnosisDesc")}</p>
                  </div>
                  <div className="space-y-2">
                    <h3 className="font-semibold text-primary">{t("treatmentProtocols")}</h3>
                    <p className="text-muted-foreground text-sm leading-relaxed">{t("treatmentProtocolsDesc")}</p>
                  </div>
                  <div className="space-y-2">
                    <h3 className="font-semibold text-primary">{t("drugInteractionAlerts")}</h3>
                    <p className="text-muted-foreground text-sm leading-relaxed">{t("drugInteractionAlertsDesc")}</p>
                  </div>
                  <div className="space-y-2">
                    <h3 className="font-semibold text-primary">{t("referralRecommendations")}</h3>
                    <p className="text-muted-foreground text-sm leading-relaxed">{t("referralRecommendationsDesc")}</p>
                  </div>
                  <div className="space-y-2">
                    <h3 className="font-semibold text-primary">{t("multilingualSupport")}</h3>
                    <p className="text-muted-foreground text-sm leading-relaxed">{t("multilingualSupportDesc")}</p>
                  </div>
                  <div className="space-y-2">
                    <h3 className="font-semibold text-primary">{t("offlineCapability")}</h3>
                    <p className="text-muted-foreground text-sm leading-relaxed">{t("offlineCapabilityDesc")}</p>
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>
        )}

        {currentView === "register" && (
          <div>
            <Button variant="outline" className="mb-4 bg-transparent" onClick={() => setCurrentView("home")}>
              ← {t("backToHome")}
            </Button>
            <PatientRegistration onPatientRegistered={handlePatientRegistered} />
          </div>
        )}

        {currentView === "diagnose" && (
          <div>
            <Button
              variant="outline"
              className="mb-4 bg-transparent"
              onClick={() => {
                setCurrentView("home")
                setDiagnosisResult(null)
              }}
            >
              ← {t("backToHome")}
            </Button>
            {!diagnosisResult ? (
              <DiagnosisForm
                initialPatientId={patientId}
                onDiagnosisComplete={handleDiagnosisComplete}
                language={language}
              />
            ) : (
              <DiagnosisResults result={diagnosisResult} onNewDiagnosis={() => setDiagnosisResult(null)} />
            )}
          </div>
        )}

        {currentView === "statistics" && (
          <div>
            <Button variant="outline" className="mb-4 bg-transparent" onClick={() => setCurrentView("home")}>
              ← {t("backToHome")}
            </Button>
            <Statistics />
          </div>
        )}
      </div>
    </div>
  )
}
