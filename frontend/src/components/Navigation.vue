<script setup lang="ts">
import Icon from './Icon.vue';
import brandLogo from '../assets/brand/berichter-light.svg';
import type { View } from '../types';
const props = defineProps<{
  current: View;
  missingCount?: number;
}>();

const emit = defineEmits<{
  navigate: [view: View, keyboard: boolean];
}>();
const items: {
  key: View;
  label: string;
  icon: string;
}[] = [{
  key: 'tagesbericht',
  label: 'Tagesbericht',
  icon: 'report'
}, {
  key: 'offene-berichte',
  label: 'Offene Berichte',
  icon: 'calendar'
}, {
  key: 'wochenarchiv',
  label: 'Wochenarchiv',
  icon: 'archive'
}];
function activate(event: MouseEvent, key: View) {
  if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
  event.preventDefault();
  emit('navigate', key, event.detail === 0);
}

function badge(key: View): number {
  return key === 'offene-berichte' ? (props.missingCount ?? 0) : 0;
}

</script>
<template>
<aside class="sidebar">
<a class="brand" href="#tagesbericht" @click="activate($event,'tagesbericht')">
<img class="brand-mark" :src="brandLogo" alt=""/>
<span>berichter.</span>
</a>
<p class="brand-caption">Dein digitales Berichtsheft</p>
<p class="nav-caption">ARBEITSBEREICH</p>
<nav aria-label="Hauptnavigation">
<a v-for="item in items" :key="item.key" :href="`#${item.key}`" class="nav-link" :class="{active:current===item.key}" :aria-label="badge(item.key) ? `${item.label}, ${badge(item.key)} fehlend` : undefined" @click="activate($event,item.key)">
<span class="nav-icon">
<Icon :name="item.icon"/>
<span v-if="badge(item.key)" class="nav-badge" aria-hidden="true">{{ badge(item.key) > 99 ? '99+' : badge(item.key) }}</span>
</span><span>{{item.label}}</span>
</a>
</nav>
</aside>
</template>
