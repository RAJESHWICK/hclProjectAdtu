"use client"

import { useState, useEffect } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { Activity, TrendingUp, Database } from "lucide-react"

export default function Statistics() {
  const [stats, setStats] = useState<any>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")

  useEffect(() => {
    fetchStatistics()
  }, [])

  const fetchStatistics = async () => {
    try {
      const response = await fetch("http://localhost:8000/statistics")
      const data = await response.json()
      setStats(data)
    } catch (err) {
      setError("Failed to load statistics")
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <Card className="medical-card">
        <CardContent className="p-12 text-center">
          <Activity className="w-12 h-12 mx-auto mb-4 animate-pulse text-[var(--color-primary)]" />
          <p className="text-[var(--color-text-secondary)]">Loading statistics...</p>
        </CardContent>
      </Card>
    )
  }

  if (error) {
    return (
      <Alert className="bg-red-50 border-red-200">
        <AlertDescription className="text-red-800">{error}</AlertDescription>
      </Alert>
    )
  }

  return (
    <div className="space-y-6">
      <Card className="medical-card">
        <CardHeader>
          <CardTitle className="text-2xl">System Statistics & Knowledge Base</CardTitle>
          <CardDescription>Overview of diagnoses and common diseases in your area</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid md:grid-cols-3 gap-6 mb-8">
            <div className="p-6 bg-blue-50 rounded-lg text-center">
              <Database className="w-12 h-12 mx-auto mb-2 text-[var(--color-primary)]" />
              <p className="text-3xl font-bold text-[var(--color-primary)]">{stats?.total_diseases || 0}</p>
              <p className="text-sm text-[var(--color-text-secondary)] mt-1">Diseases in Knowledge Base</p>
            </div>

            <div className="p-6 bg-green-50 rounded-lg text-center">
              <Activity className="w-12 h-12 mx-auto mb-2 text-[var(--color-success)]" />
              <p className="text-3xl font-bold text-[var(--color-success)]">{stats?.total_consultations || 0}</p>
              <p className="text-sm text-[var(--color-text-secondary)] mt-1">Total Consultations</p>
            </div>

            <div className="p-6 bg-purple-50 rounded-lg text-center">
              <TrendingUp className="w-12 h-12 mx-auto mb-2 text-purple-600" />
              <p className="text-3xl font-bold text-purple-600">{stats?.top_diseases?.[0]?.name || "N/A"}</p>
              <p className="text-sm text-[var(--color-text-secondary)] mt-1">Most Common Disease</p>
            </div>
          </div>

          {stats?.top_diseases && stats.top_diseases.length > 0 && (
            <div>
              <h3 className="text-xl font-semibold mb-4">Top 10 Most Common Diseases</h3>
              <div className="space-y-3">
                {stats.top_diseases.map((disease: any, index: number) => (
                  <div key={index} className="flex items-center gap-4 p-3 bg-[var(--color-surface)] rounded-lg">
                    <span className="text-2xl font-bold text-[var(--color-text-secondary)] w-8">{index + 1}</span>
                    <div className="flex-1">
                      <p className="font-semibold">{disease.name}</p>
                      <p className="text-sm text-[var(--color-text-secondary)]">
                        {disease.count} consultation{disease.count !== 1 ? "s" : ""}
                      </p>
                    </div>
                    <div className="w-48 bg-gray-200 rounded-full h-3">
                      <div
                        className="bg-[var(--color-primary)] h-3 rounded-full transition-all"
                        style={{
                          width: `${(disease.count / (stats.top_diseases[0]?.count || 1)) * 100}%`,
                        }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
