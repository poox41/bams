import day from 'dayjs';

export default function unixDateFilter(
  timestamp = 0,
  pattern = 'YYYY-MM-DD HH:mm:ss',
) {
  return day( // eslint-disable-line
    Math.floor(timestamp.valueOf() * 1000) || 0,
  ).format(pattern);  // eslint-disable-line
}
