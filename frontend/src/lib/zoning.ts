import type { components } from "./api.generated";

type Schemas = components["schemas"];
export type Options = Schemas["OptionsResponse"];
export type LookupBody = Schemas["LookupRequest-Input"];
export type Lookup = Schemas["LookupResponse"];
export type Rule = Schemas["RuleView"];
export type Road = Schemas["RoadView"];
export type Sources = Schemas["SourcesResponse"];

export type Form = {
  investigation: LookupBody["investigation"];
  authority: string;
  classification: string;
  special_area: string;
  old_city_zone: string;
  residential_category: string;
  proposed_use: string;
  plot_area: string;
  plot_area_unit: string;
  road_name: string;
  road_id: string;
  road_width: string;
  road_width_unit: string;
  rear_boundary: string;
  rear_street_width: string;
  side_street_width: string;
  area_name: string;
};
export type Field = keyof Form;
export type Measure = "plot_area" | "road_width" | "rear_street_width" | "side_street_width";
/** Questions that only settle a printed exception. The form keeps them folded away. */
export const optionalFields = ["rear_boundary", "rear_street_width", "side_street_width"] as const;

export const emptyForm: Form = {
  investigation: "building_limits", authority: "unknown", classification: "unknown", special_area: "unknown", old_city_zone: "unknown",
  residential_category: "unknown", proposed_use: "unknown", plot_area: "", plot_area_unit: "sq_yd",
  road_name: "", road_id: "", road_width: "", road_width_unit: "ft",
  rear_boundary: "unknown", rear_street_width: "", side_street_width: "", area_name: "",
};

const education = ["primary_school", "secondary_school", "college", "university", "clinic", "hospital"];
const toSquareYards: Record<string, number> = { sq_yd: 1, sq_ft: 1 / 9, sq_m: 1 / 0.83612736 };

/** Every street width uses one unit, so the form cannot mix feet and metres. */
export function unitField(name: Measure) {
  return name === "plot_area" ? "plot_area_unit" as const : "road_width_unit" as const;
}

export function cleanNumber(value: string) {
  return value.replaceAll(",", "").trim();
}

/** Only the questions that can change this answer. */
export function visibleFields(form: Form): Set<Field> {
  const fields = new Set<Field>(["investigation", "authority"]);
  if (form.authority !== "sbca" && form.authority !== "unknown") return fields;
  const add = (...names: Field[]) => names.forEach(name => fields.add(name));
  if (form.investigation === "road") {
    add("road_name");
  } else if (form.investigation === "change_of_use") {
    add("classification", "proposed_use");
    if (form.classification === "residential_house") {
      add("special_area");
      if (education.includes(form.proposed_use)) add("plot_area", "road_width");
      else if (!["unknown", "residential"].includes(form.proposed_use)) add("road_name", "road_width");
    }
  } else {
    if (form.investigation === "building_limits") add("classification");
    add("plot_area", "special_area");
    const house = form.investigation === "height" || form.classification === "residential_house";
    // Categories G and H are printed only for very large house plots. This only decides
    // whether to ask. The server does the exact comparison.
    if (house && Number(cleanNumber(form.plot_area)) * toSquareYards[form.plot_area_unit] >= 3347) add("residential_category");
    if (form.investigation === "building_limits") {
      const shop = ["commercial", "residential_cum_commercial"].includes(form.classification);
      if (form.special_area === "old_city") {
        add("old_city_zone");
        if (shop || form.classification === "residential_house") add("road_width");
      }
      // The High Density Zones print no exception that these answers would settle.
      if (!["other_high_density", "clifton_high_density"].includes(form.special_area)) {
        if (shop) add("rear_boundary", "side_street_width");
        if (shop && form.rear_boundary === "public_street_or_open_space") add("rear_street_width");
        if (form.classification === "residential_house") add("rear_boundary");
      }
    }
  }
  add("area_name");
  return fields;
}

export function validate(form: Form): Partial<Record<Field, string>> {
  const fields = visibleFields(form);
  const errors: Partial<Record<Field, string>> = {};
  const check = (name: Measure, places: number, max: number) => {
    const value = cleanNumber(form[name]);
    if (!fields.has(name) || !value) return;
    if (!/^\d+(\.\d+)?$/.test(value) || Number(value) <= 0) errors[name] = "Enter a number above zero, or leave this empty.";
    else if ((value.split(".")[1] ?? "").length > places) errors[name] = `Use at most ${places} decimal places.`;
    else if (Number(value) > max) errors[name] = `Enter a number up to ${max.toLocaleString("en-US")}.`;
  };
  check("plot_area", 4, 10_000_000);
  for (const name of ["road_width", "rear_street_width", "side_street_width"] as const) check(name, 3, 2000);
  return errors;
}

/** Hidden answers are never sent, so an old answer cannot change a new check. */
export function buildRequest(form: Form): LookupBody {
  const fields = visibleFields(form);
  const body: Record<string, string> = { investigation: form.investigation, authority: form.authority };
  for (const name of ["classification", "special_area", "old_city_zone", "residential_category", "proposed_use", "rear_boundary"] as const) {
    if (fields.has(name)) body[name] = form[name];
  }
  if (form.investigation === "height" && fields.has("plot_area")) body.classification = "residential_house";
  for (const name of ["plot_area", "road_width", "rear_street_width", "side_street_width"] as const) {
    const value = cleanNumber(form[name]);
    if (fields.has(name) && value) {
      body[name] = value;
      const unit = unitField(name);
      body[unit] = form[unit];
    }
  }
  for (const name of ["road_name", "area_name"] as const) {
    if (fields.has(name) && form[name].trim()) body[name] = form[name].trim();
  }
  if (fields.has("road_name") && form.road_id) body.road_id = form.road_id;
  return body as LookupBody;
}

export function formFromRequest(request: Schemas["LookupRequest-Output"]): Form {
  const form = { ...emptyForm };
  for (const name of Object.keys(form) as Field[]) {
    const value = request[name];
    if (value !== null && value !== undefined) (form as Record<Field, string>)[name] = String(value);
  }
  return form;
}

export class ZoningError extends Error {}

async function read(path: string, init?: RequestInit): Promise<unknown> {
  let response: Response;
  try {
    response = await fetch(`/api/v1/karachi/zoning/${path}`, { cache: "no-store", ...init });
  } catch (error) {
    if (error instanceof DOMException && error.name === "AbortError") throw error;
    throw new ZoningError("The rules service could not be reached. Check your connection, then try again.");
  }
  if (response.ok) return response.json();
  throw new ZoningError({
    422: "One of the answers was not accepted. Check the plot size and road details.",
    429: "Too many checks are running right now. Wait a minute, then try again.",
  }[response.status] ?? "The rules service is not available right now. Your answers are kept, so you can try again.");
}

export async function fetchOptions(signal?: AbortSignal): Promise<Options> {
  const data = await read("options", { signal }) as Options;
  if (!Array.isArray(data?.authorities)) throw new ZoningError("The rules service sent an unreadable reply.");
  return data;
}

export async function lookup(body: LookupBody, signal?: AbortSignal): Promise<Lookup> {
  const data = await read("lookup", {
    method: "POST", signal, body: JSON.stringify(body), headers: { "Content-Type": "application/json" },
  }) as Lookup;
  if (typeof data?.outcome !== "string" || !Array.isArray(data.matching_rules)) throw new ZoningError("The rules service sent an unreadable reply.");
  return data;
}

export function megabytes(bytes: number) {
  return bytes < 10_000_000 ? (bytes / 1e6).toFixed(1) : String(Math.round(bytes / 1e6));
}

export function formatDate(value: string) {
  return new Date(value + "T00:00:00Z").toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });
}
