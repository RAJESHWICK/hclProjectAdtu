"use client"

import { Button } from "@/components/ui/button"
import { Card, CardContent } from "@/components/ui/card"
import { Sun, Moon, Coffee } from "lucide-react"
import { useTheme } from "@/lib/theme-context"

export default function ThemeSelector() {
  const { theme, setTheme } = useTheme()

  return (
    <Card className="medical-card">
      <CardContent className="p-4">
        <div className="flex items-center gap-3 mb-3">
          <Sun className="w-5 h-5 text-primary" />
          <span className="font-semibold">Theme / थीम / தீம் / থিম</span>
        </div>
        <div className="grid grid-cols-3 gap-2">
          <Button
            onClick={() => setTheme("light")}
            variant={theme === "light" ? "default" : "outline"}
            className={`flex flex-col gap-1 h-auto py-3 ${theme === "light" ? "bg-primary text-primary-foreground" : ""}`}
          >
            <Sun className="w-5 h-5" />
            <span className="text-xs">Light</span>
          </Button>
          <Button
            onClick={() => setTheme("dark")}
            variant={theme === "dark" ? "default" : "outline"}
            className={`flex flex-col gap-1 h-auto py-3 ${theme === "dark" ? "bg-primary text-primary-foreground" : ""}`}
          >
            <Moon className="w-5 h-5" />
            <span className="text-xs">Dark</span>
          </Button>
          <Button
            onClick={() => setTheme("cappuccino")}
            variant={theme === "cappuccino" ? "default" : "outline"}
            className={`flex flex-col gap-1 h-auto py-3 ${theme === "cappuccino" ? "bg-primary text-primary-foreground" : ""}`}
          >
            <Coffee className="w-5 h-5" />
            <span className="text-xs">Cappuccino</span>
          </Button>
        </div>
      </CardContent>
    </Card>
  )
}
