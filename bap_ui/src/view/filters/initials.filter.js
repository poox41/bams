// filter the first two letters of the project name
export default function initailsFilter(name = '') {
  if (name.length === 0) return 'Hi';
  return name.substring(0, 1).toUpperCase();
}
