"use client";

import { useEffect } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";

import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { useMe, useUpdateMe } from "@/lib/hooks/useMe";
import { userUpdateSchema, type UserUpdate } from "@/lib/schemas/user";

export default function ProfilePage() {
  const me = useMe();
  const updateMe = useUpdateMe();
  const { register, handleSubmit, reset } = useForm<UserUpdate>({
    resolver: zodResolver(userUpdateSchema),
  });

  // Populate the form once the profile loads.
  useEffect(() => {
    if (me.data) {
      reset({
        full_name: me.data.full_name ?? "",
        city: me.data.city ?? "",
        state: me.data.state ?? "",
      });
    }
  }, [me.data, reset]);

  if (me.isLoading) {
    return <p className="text-muted-foreground">Loading profile…</p>;
  }
  if (me.isError) {
    return <p className="text-destructive">{me.error.detail}</p>;
  }

  return (
    <Card className="mx-auto max-w-lg">
      <CardHeader>
        <CardTitle>Your profile</CardTitle>
        <CardDescription>
          City drives the &ldquo;available in your city&rdquo; business rule for
          recommendations.
        </CardDescription>
      </CardHeader>
      <form onSubmit={handleSubmit((values) => updateMe.mutate(values))}>
        <CardContent className="space-y-4">
          <div className="space-y-2">
            <Label>Email</Label>
            <Input value={me.data?.email ?? ""} disabled />
          </div>
          <div className="space-y-2">
            <Label htmlFor="full_name">Full name</Label>
            <Input id="full_name" {...register("full_name")} />
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label htmlFor="city">City</Label>
              <Input id="city" {...register("city")} />
            </div>
            <div className="space-y-2">
              <Label htmlFor="state">State</Label>
              <Input id="state" {...register("state")} />
            </div>
          </div>
          <div className="flex items-center gap-3">
            <Button type="submit" disabled={updateMe.isPending}>
              {updateMe.isPending ? "Saving…" : "Save changes"}
            </Button>
            {updateMe.isSuccess && (
              <span className="text-sm text-muted-foreground">Saved.</span>
            )}
            {updateMe.isError && (
              <span className="text-sm text-destructive">{updateMe.error.detail}</span>
            )}
          </div>
        </CardContent>
      </form>
    </Card>
  );
}
