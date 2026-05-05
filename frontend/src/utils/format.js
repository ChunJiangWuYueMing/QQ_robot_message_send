import dayjs from "dayjs";

export function formatDateTime(value) {
  if (!value) {
    return "--";
  }
  return dayjs(value).format("YYYY-MM-DD HH:mm:ss");
}

export function formatPercent(value) {
  if (value === null || value === undefined || Number.isNaN(value)) {
    return "--";
  }
  return `${(Number(value) * 100).toFixed(1)}%`;
}

export function toDateTimeLocalInput(value = new Date()) {
  return dayjs(value).format("YYYY-MM-DDTHH:mm");
}
