"use client";

import { useRouter } from "next/navigation";
import { IconButton } from "@/components/ui/IconButton";
import { logout } from "@/lib/auth";

export function LogoutButton() {
  const router = useRouter();
  return (
    <IconButton
      icon="logout"
      label="Log out"
      variant="ghost"
      onClick={() => {
        logout();
        router.push("/login");
      }}
    />
  );
}
