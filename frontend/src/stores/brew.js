import { defineStore } from 'pinia'
import { ref } from 'vue'
import { brewApi, recipeApi, socialApi } from '../api'

export const useBrewStore = defineStore('brew', () => {
  const recipes = ref([])
  const brews = ref([])
  const insights = ref([])
  const posts = ref([])

  async function fetchRecipes(params = {}) {
    const { data } = await recipeApi.list(params)
    recipes.value = data
  }

  async function fetchBrews(params = {}) {
    const { data } = await brewApi.list(params)
    brews.value = data
  }

  async function fetchInsights() {
    const { data } = await brewApi.compare()
    insights.value = data
  }

  async function fetchPosts() {
    const { data } = await socialApi.listPosts()
    posts.value = data
  }

  return {
    recipes,
    brews,
    insights,
    posts,
    fetchRecipes,
    fetchBrews,
    fetchInsights,
    fetchPosts,
  }
})
