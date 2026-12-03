<script setup lang="ts">
import { onMounted, onUnmounted, shallowRef, useTemplateRef } from 'vue'

const CELL = 40

const svg = useTemplateRef<SVGSVGElement>('grid')
const cells = shallowRef<{ x: number; y: number }[]>([])
const active = shallowRef<number | null>(null)

let columns = 0
let rows = 0
let observer: ResizeObserver | null = null
let host: HTMLElement | null = null

function build(width: number, height: number): void {
  columns = Math.ceil(width / CELL)
  rows = Math.ceil(height / CELL)
  active.value = null

  const total = columns * rows
  cells.value = Array.from({ length: total }, (_, index) => ({
    x: (index % columns) * CELL,
    y: Math.floor(index / columns) * CELL,
  }))
}

function measure(): void {
  const rect = svg.value?.getBoundingClientRect()
  if (!rect) return
  const nextColumns = Math.ceil(rect.width / CELL)
  const nextRows = Math.ceil(rect.height / CELL)
  if (nextColumns !== columns || nextRows !== rows) build(rect.width, rect.height)
}

function setActive(index: number | null): void {
  active.value = index
}

function onPointerMove(event: PointerEvent): void {
  const rect = svg.value?.getBoundingClientRect()
  if (!rect) return
  const column = Math.floor((event.clientX - rect.left) / CELL)
  const row = Math.floor((event.clientY - rect.top) / CELL)
  const inGrid = column >= 0 && row >= 0 && column < columns && row < rows
  setActive(inGrid ? row * columns + column : null)
}

function onPointerLeave(): void {
  setActive(null)
}

onMounted(() => {
  const element = svg.value
  if (!element || typeof ResizeObserver === 'undefined') return

  host = element.parentElement
  observer = new ResizeObserver(measure)
  observer.observe(element)
  measure()

  host?.addEventListener('pointermove', onPointerMove)
  host?.addEventListener('pointerleave', onPointerLeave)
})

onUnmounted(() => {
  observer?.disconnect()
  host?.removeEventListener('pointermove', onPointerMove)
  host?.removeEventListener('pointerleave', onPointerLeave)
})
</script>

<template>
  <svg ref="grid" class="interactive-grid" data-slot="interactive-grid" aria-hidden="true">
    <rect
      v-for="(cell, index) in cells"
      :key="index"
      :x="cell.x"
      :y="cell.y"
      :width="CELL"
      :height="CELL"
      fill="currentColor"
      stroke="currentColor"
      stroke-opacity="0.1"
      :class="{ 'is-active': index === active }"
    />
  </svg>
</template>
