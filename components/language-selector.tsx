"use client"

import { Button } from "@/components/ui/button"
import { Card, CardContent } from "@/components/ui/card"
import { Globe } from "lucide-react"
import type { Language } from "@/lib/translations"
import { getTranslation } from "@/lib/translations"

interface LanguageSelectorProps {
  currentLanguage: Language
  onLanguageChange: (language: Language) => void
}

const languages: Array<{ code: Language; name: string; native: string }> = [
  { code: "english", name: "English", native: "English" },
  { code: "hindi", name: "Hindi", native: "हिंदी" },
  { code: "tamil", name: "Tamil", native: "தமிழ்" },
  { code: "assamese", name: "Assamese", native: "অসমীয়া" },
  { code: "bengali", name: "Bengali", native: "বাংলা" },
]

export default function LanguageSelector({ currentLanguage, onLanguageChange }: LanguageSelectorProps) {
  return (
    <Card className="medical-card">
      <CardContent className="p-4">
        <div className="flex items-center gap-3 mb-3">
          <Globe className="w-5 h-5 text-primary" />
          <span className="font-semibold">{getTranslation(currentLanguage, "selectLanguage")}</span>
        </div>
        <div className="grid grid-cols-2 md:grid-cols-5 gap-2">
          {languages.map((lang) => (
            <Button
              key={lang.code}
              onClick={() => onLanguageChange(lang.code)}
              variant={currentLanguage === lang.code ? "default" : "outline"}
              className={`${currentLanguage === lang.code ? "bg-primary text-primary-foreground" : ""}`}
            >
              <div className="text-center">
                <div className="font-semibold">{lang.name}</div>
                <div className="text-xs">{lang.native}</div>
              </div>
            </Button>
          ))}
        </div>
      </CardContent>
    </Card>
  )
}
