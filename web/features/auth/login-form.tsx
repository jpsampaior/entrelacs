"use client"

import { zodResolver } from "@hookform/resolvers/zod"
import { CircleAlert, Loader2 } from "lucide-react"
import { useRouter } from "next/navigation"
import { useEffect } from "react"
import { useForm } from "react-hook-form"
import { z } from "zod"

import { Logo } from "@/components/logo"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { QUESTIONS } from "@/features/checkin/questions"
import { errorMessage } from "@/lib/api/errors"

import { homeFor, useLogin, useMe } from "./use-session"

const loginSchema = z.object({
  email: z.email({ error: "Enter a valid email address." }),
  password: z.string().min(1, { error: "Enter your password." }),
})

type LoginValues = z.infer<typeof loginSchema>

export function LoginForm() {
  const router = useRouter()
  const me = useMe()
  const login = useLogin()
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<LoginValues>({
    resolver: zodResolver(loginSchema),
    defaultValues: { email: "", password: "" },
  })

  const signedInAs = me.data?.role
  useEffect(() => {
    if (signedInAs) router.replace(homeFor(signedInAs))
  }, [signedInAs, router])

  const onSubmit = handleSubmit((values) => login.mutate(values))

  return (
    <main className="grid flex-1 lg:grid-cols-2">
      <section
        aria-label="About this check-in"
        className="flex flex-col gap-8 bg-primary px-4 pt-6 pb-8 text-on-navy sm:px-10 sm:pt-8 sm:pb-10 lg:px-16 lg:py-10"
      >
        <Logo className="h-8 w-auto self-start" />
        <div className="flex max-w-xl flex-col gap-4 lg:my-auto">
          <p className="text-3xl font-bold tracking-tight text-balance text-on-navy lg:text-5xl lg:leading-tight">
            Three questions. Yours alone.
          </p>
          <p className="text-lg text-on-navy-muted">
            Answer from 0 to 10 and see your score right away. Your HR team only
            sees team averages, and only when five or more people have answered.
          </p>
          <ol className="mt-4 hidden border-t border-navy-line lg:block">
            {QUESTIONS.map((question) => (
              <li
                key={question.key}
                className="flex items-baseline gap-4 border-b border-navy-line py-4 text-lg"
              >
                <span
                  aria-hidden
                  className="w-12 shrink-0 font-numeral text-3xl text-brand-on-navy italic"
                >
                  {question.numeral}
                </span>
                {question.text}
              </li>
            ))}
          </ol>
        </div>
        <p className="hidden text-sm text-on-navy-muted lg:block">
          A fictional assessment for a hiring exercise. It has no clinical
          meaning.
        </p>
      </section>

      <section className="flex items-center justify-center bg-card px-4 pt-10 pb-12">
        <form
          onSubmit={onSubmit}
          noValidate
          className="flex w-full max-w-sm flex-col gap-5"
        >
          <div className="flex flex-col gap-1.5">
            <h1 className="text-3xl font-bold tracking-tight text-heading">
              Sign in
            </h1>
            <p className="text-muted-foreground">
              Use your work email and password.
            </p>
          </div>
          {login.isError && (
            <Alert variant="destructive" role="alert">
              <CircleAlert aria-hidden />
              <AlertDescription>{errorMessage(login.error)}</AlertDescription>
            </Alert>
          )}
          <div className="flex flex-col gap-2">
            <Label htmlFor="email">Email</Label>
            <Input
              id="email"
              type="email"
              autoComplete="username"
              aria-invalid={errors.email ? true : undefined}
              aria-describedby={errors.email ? "email-error" : undefined}
              {...register("email")}
            />
            {errors.email && (
              <p
                id="email-error"
                className="flex items-center gap-1.5 text-sm text-destructive"
              >
                <CircleAlert className="size-4" aria-hidden />
                {errors.email.message}
              </p>
            )}
          </div>
          <div className="flex flex-col gap-2">
            <Label htmlFor="password">Password</Label>
            <Input
              id="password"
              type="password"
              autoComplete="current-password"
              aria-invalid={errors.password ? true : undefined}
              aria-describedby={errors.password ? "password-error" : undefined}
              {...register("password")}
            />
            {errors.password && (
              <p
                id="password-error"
                className="flex items-center gap-1.5 text-sm text-destructive"
              >
                <CircleAlert className="size-4" aria-hidden />
                {errors.password.message}
              </p>
            )}
          </div>
          <Button
            type="submit"
            className="w-full"
            disabled={login.isPending}
            aria-busy={login.isPending}
          >
            {login.isPending && (
              <Loader2 className="animate-spin" aria-hidden />
            )}
            Sign in
          </Button>
          <p className="border-t pt-5 text-sm text-muted-foreground">
            Demo accounts are listed in the README.
          </p>
        </form>
      </section>
    </main>
  )
}
