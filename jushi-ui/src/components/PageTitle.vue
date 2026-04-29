<template><div class="section-title"><h2><span>{{ icon }}</span>{{ title }}</h2><div class="time"><slot /></div></div></template>
<script setup>defineProps({ title:String, icon:{type:String,default:'▥'} })</script>
