import {
  scaleLinear,
  scaleTime
} from 'd3-scale'

import {
  event,
  mouse,
  select,
  selectAll,
  clientPoint
} from 'd3-selection'

import {
  arc,
  area,
  line,
  pie
} from 'd3-shape'

import {
  bisector,
  extent,
  max
} from 'd3-array'

import {
  axisBottom,
  axisLeft,
  axisRight
} from 'd3-axis'

import {
  timeFormat
} from 'd3-time-format'

const getEvent = () => event

export default {
  axisBottom,
  axisLeft,
  axisRight,
  arc,
  area,
  bisector,
  clientPoint,
  extent,
  event,
  getEvent,
  line,
  max,
  mouse,
  pie,
  scaleLinear,
  scaleTime,
  select,
  selectAll,
  timeFormat
}
