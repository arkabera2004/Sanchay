"use client";

import { useEffect, useState } from "react";
import { api, getCurrentOfficer, setCurrentOfficer } from "@/lib/api";
import { Dropdown } from "@/components/ui/Dropdown";

const DEFAULT_OFFICER = "Stores Officer";

export function OfficerSelector() {
  const [officers, setOfficers] = useState<string[]>([]);
  const [officer, setOfficer] = useState(() => getCurrentOfficer() ?? DEFAULT_OFFICER);

  useEffect(() => {
    api.officers().then(setOfficers).catch(() => setOfficers([]));
  }, []);

  function handleChange(value: string) {
    setOfficer(value);
    setCurrentOfficer(value);
  }

  return (
    <Dropdown
      label="Acting as"
      value={officer}
      onChange={handleChange}
      options={officers.map((name) => ({ value: name, label: name }))}
    />
  );
}
