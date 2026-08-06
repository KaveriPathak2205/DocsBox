import React, { useCallback, useEffect, useMemo, useState } from 'react';
import {
  View, Text, TextInput, StyleSheet, TouchableOpacity, ScrollView,
  RefreshControl, ActivityIndicator, FlatList,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Feather } from '@expo/vector-icons';
import { useRouter, useFocusEffect } from 'expo-router';
import { Image } from 'expo-image';
import * as Haptics from 'expo-haptics';

import { useTheme } from '@/src/theme/ThemeProvider';
import { useAuth } from '@/src/auth/AuthProvider';
import { Brand } from '@/src/components/Brand';
import { FONTS, SPACING, RADIUS, CATEGORY_LABELS } from '@/src/theme/tokens';
import { api, DocCard } from '@/src/api/client';

const CATEGORIES = ['all', 'lang', 'frame', 'db', 'cloud', 'api', 'tool'] as const;

export default function DashboardScreen() {
  const { theme, toggle } = useTheme();
  const { user, logout } = useAuth();
  const router = useRouter();
  const [docs, setDocs] = useState<DocCard[]>([]);
  const [recent, setRecent] = useState<DocCard[]>([]);
  const [favorites, setFavorites] = useState<DocCard[]>([]);
  const [favSlugs, setFavSlugs] = useState<Set<string>>(new Set());
  const [category, setCategory] = useState<string>('all');
  const [query, setQuery] = useState('');
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

  const load = useCallback(async () => {
    // Load each endpoint independently so a failure in one (e.g. token
    // stored from another environment, transient network hiccup) doesn't
    // wipe out the docs grid.
    const [docsRes, recentRes, favsRes, favSlugsRes] = await Promise.allSettled([
      api.listDocs(), api.recent(), api.favorites(), api.favoriteSlugs(),
    ]);
    if (docsRes.status === 'fulfilled') setDocs(docsRes.value);
    else console.warn('[dashboard] listDocs failed:', docsRes.reason);

    if (recentRes.status === 'fulfilled') setRecent(recentRes.value);
    else setRecent([]);

    if (favsRes.status === 'fulfilled') setFavorites(favsRes.value);
    else setFavorites([]);

    if (favSlugsRes.status === 'fulfilled') setFavSlugs(new Set(favSlugsRes.value));
    else setFavSlugs(new Set());

    setLoading(false);
    setRefreshing(false);
  }, []);

  useEffect(() => { load(); }, [load]);
  useFocusEffect(useCallback(() => { load(); }, [load]));

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return docs.filter(d => {
      const catMatch = category === 'all' || d.category === category;
      if (!catMatch) return false;
      if (!q) return true;
      return (
        d.name.toLowerCase().includes(q) ||
        d.description.toLowerCase().includes(q) ||
        d.category_label.toLowerCase().includes(q) ||
        d.tag.toLowerCase().includes(q)
      );
    });
  }, [docs, category, query]);

  const toggleFav = async (slug: string) => {
    Haptics.selectionAsync();
    const isFav = favSlugs.has(slug);
    const next = new Set(favSlugs);
    if (isFav) next.delete(slug); else next.add(slug);
    setFavSlugs(next);
    try {
      if (isFav) await api.removeFavorite(slug); else await api.addFavorite(slug);
      const [f, fs] = await Promise.all([api.favorites(), api.favoriteSlugs()]);
      setFavorites(f); setFavSlugs(new Set(fs));
    } catch { /* rollback ignored — UI still fine on refresh */ }
  };

  const openDoc = (slug: string) => {
    Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Light);
    router.push(`/doc/${slug}`);
  };

  if (loading) {
    return (
      <SafeAreaView style={[styles.safe, { backgroundColor: theme.bg }]} edges={['top']}>
        <View style={{ flex: 1, alignItems: 'center', justifyContent: 'center' }}>
          <ActivityIndicator color={theme.brand} />
        </View>
      </SafeAreaView>
    );
  }

  return (
    <SafeAreaView style={[styles.safe, { backgroundColor: theme.bg }]} edges={['top']}>
      {/* Top bar */}
      <View style={[styles.topbar, { borderColor: theme.border }]}>
        <Brand size={18} />
        <View style={styles.topRight}>
          <TouchableOpacity
            onPress={toggle}
            style={[styles.iconBtn, { backgroundColor: theme.surface, borderColor: theme.border }]}
            testID="theme-toggle-btn"
          >
            <Feather name={theme.name === 'dark' ? 'sun' : 'moon'} size={16} color={theme.textSecondary} />
          </TouchableOpacity>
          <TouchableOpacity
            onPress={logout}
            style={[styles.iconBtn, { backgroundColor: theme.surface, borderColor: theme.border }]}
            testID="logout-btn"
          >
            <Feather name="log-out" size={16} color={theme.textSecondary} />
          </TouchableOpacity>
          <View style={[styles.avatar, { backgroundColor: theme.surfaceHover, borderColor: theme.border }]}>
            <Text style={{ color: theme.brand, fontFamily: FONTS.displayBold, fontSize: 13 }}>
              {(user?.name || user?.email || '?').slice(0, 2).toUpperCase()}
            </Text>
          </View>
        </View>
      </View>

      <FlatList
        data={[]}
        keyExtractor={() => 'x'}
        renderItem={null as any}
        refreshControl={
          <RefreshControl
            refreshing={refreshing}
            onRefresh={() => { setRefreshing(true); load(); }}
            tintColor={theme.brand}
          />
        }
        ListHeaderComponent={
          <View style={styles.body}>
            {/* Search */}
            <View style={[styles.search, { backgroundColor: theme.surface, borderColor: theme.border }]}>
              <Feather name="search" size={16} color={theme.textMuted} />
              <TextInput
                testID="dashboard-search-input"
                value={query}
                onChangeText={setQuery}
                placeholder="Search language, framework, or API…"
                placeholderTextColor={theme.textMuted}
                style={[styles.searchInput, { color: theme.text, fontFamily: FONTS.body }]}
                autoCapitalize="none"
                autoCorrect={false}
              />
              {!!query && (
                <TouchableOpacity onPress={() => setQuery('')} testID="clear-search-btn">
                  <Feather name="x" size={16} color={theme.textMuted} />
                </TouchableOpacity>
              )}
            </View>

            {/* Category pills - single-line horizontal scroll */}
            <View style={styles.pillsWrap}>
              <ScrollView
                horizontal
                showsHorizontalScrollIndicator={false}
                contentContainerStyle={styles.pillsRow}
              >
                {CATEGORIES.map(c => {
                  const active = category === c;
                  return (
                    <TouchableOpacity
                      key={c}
                      testID={`pill-${c}`}
                      onPress={() => { Haptics.selectionAsync(); setCategory(c); }}
                      style={[
                        styles.pill,
                        {
                          backgroundColor: active ? 'transparent' : theme.surface,
                          borderColor: active ? theme.brand : theme.border,
                        },
                      ]}
                    >
                      <Text style={{
                        color: active ? theme.brand : theme.textSecondary,
                        fontFamily: active ? FONTS.bodyBold : FONTS.bodyMed,
                        fontSize: 13,
                      }}>
                        {CATEGORY_LABELS[c]}
                      </Text>
                    </TouchableOpacity>
                  );
                })}
              </ScrollView>
            </View>

            {/* Recently viewed */}
            {recent.length > 0 && (
              <SectionHeader title="Continue where you left off" meta="recently viewed" theme={theme} />
            )}
            {recent.length > 0 && (
              <ScrollView
                horizontal
                showsHorizontalScrollIndicator={false}
                contentContainerStyle={styles.hscroll}
              >
                {recent.slice(0, 8).map(d => (
                  <MiniCard key={d.slug} doc={d} onPress={() => openDoc(d.slug)} theme={theme} fav={favSlugs.has(d.slug)} />
                ))}
              </ScrollView>
            )}

            {/* Favorites */}
            {favorites.length > 0 && (
              <>
                <SectionHeader title="Your favorites" meta={`${favorites.length} saved`} theme={theme} />
                <ScrollView
                  horizontal
                  showsHorizontalScrollIndicator={false}
                  contentContainerStyle={styles.hscroll}
                >
                  {favorites.map(d => (
                    <MiniCard key={d.slug} doc={d} onPress={() => openDoc(d.slug)} theme={theme} fav />
                  ))}
                </ScrollView>
              </>
            )}

            {/* Grid */}
            <SectionHeader title="Browse all documentation" meta={`${filtered.length} docs`} theme={theme} />
            <View style={styles.grid}>
              {filtered.map(d => (
                <DocCardView
                  key={d.slug}
                  doc={d}
                  onPress={() => openDoc(d.slug)}
                  onToggleFav={() => toggleFav(d.slug)}
                  fav={favSlugs.has(d.slug)}
                  theme={theme}
                />
              ))}
            </View>

            {filtered.length === 0 && (
              <View style={styles.empty} testID="no-results">
                <Feather name="search" size={28} color={theme.textMuted} />
                <Text style={{ color: theme.textMuted, marginTop: SPACING.md, fontFamily: FONTS.body, fontSize: 14 }}>
                  No docs match your search. Try a different keyword.
                </Text>
              </View>
            )}
          </View>
        }
      />
    </SafeAreaView>
  );
}

// ---------- subcomponents ----------
function SectionHeader({ title, meta, theme }: any) {
  return (
    <View style={styles.sectionHeader}>
      <Text style={{ color: theme.text, fontFamily: FONTS.displayBold, fontSize: 16 }}>{title}</Text>
      <Text style={{ color: theme.textMuted, fontFamily: FONTS.mono, fontSize: 11, textTransform: 'uppercase', letterSpacing: 0.7 }}>
        {meta}
      </Text>
    </View>
  );
}

function MiniCard({ doc, onPress, theme, fav }: any) {
  return (
    <TouchableOpacity
      testID={`mini-card-${doc.slug}`}
      onPress={onPress}
      style={[styles.miniCard, { backgroundColor: theme.surface, borderColor: theme.border }]}
    >
      <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' }}>
        <Text style={{ color: theme.text, fontFamily: FONTS.bodyBold, fontSize: 14 }}>{doc.name}</Text>
        {fav && <Feather name="star" size={13} color={theme.brand} />}
      </View>
      <Text style={{ color: theme.textMuted, fontFamily: FONTS.mono, fontSize: 11, marginTop: 4 }}>
        {doc.category_label.toLowerCase()}
      </Text>
    </TouchableOpacity>
  );
}

function DocCardView({ doc, onPress, onToggleFav, fav, theme }: any) {
  return (
    <TouchableOpacity
      testID={`doc-card-${doc.slug}`}
      onPress={onPress}
      style={[styles.card, { backgroundColor: theme.surface, borderColor: theme.border }]}
      activeOpacity={0.85}
    >
      <View style={[styles.docTab, { backgroundColor: doc.tab_color }]}>
        <Text style={{ color: '#10131c', fontFamily: FONTS.monoMed, fontSize: 10, letterSpacing: 0.6 }}>
          {doc.tab_label}
        </Text>
      </View>
      <TouchableOpacity
        onPress={onToggleFav}
        style={styles.starBtn}
        testID={`fav-btn-${doc.slug}`}
        hitSlop={{ top: 10, bottom: 10, left: 10, right: 10 }}
      >
        <Feather
          name={fav ? 'star' : 'star'}
          size={16}
          color={fav ? theme.brand : theme.textMuted}
          style={fav ? undefined : { opacity: 0.5 }}
        />
      </TouchableOpacity>
      <View style={styles.cardHeader}>
        <Image source={{ uri: doc.logo_url }} style={styles.cardLogo} contentFit="contain" transition={200} />
        <Text style={{ color: theme.text, fontFamily: FONTS.displayBold, fontSize: 16 }}>{doc.name}</Text>
      </View>
      <Text style={{ color: theme.textSecondary, fontFamily: FONTS.body, fontSize: 12.5, lineHeight: 18 }}>
        {doc.description}
      </Text>
      <View style={styles.cardFoot}>
        <Text style={{ color: theme.textMuted, fontFamily: FONTS.mono, fontSize: 11 }}>{doc.tag}</Text>
        <Feather name="arrow-right" size={14} color={theme.textMuted} />
      </View>
    </TouchableOpacity>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1 },
  topbar: {
    height: 60, borderBottomWidth: 1,
    flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between',
    paddingHorizontal: SPACING.xl,
  },
  topRight: { flexDirection: 'row', alignItems: 'center', gap: SPACING.sm },
  iconBtn: {
    width: 36, height: 36, borderRadius: RADIUS.md, borderWidth: 1,
    alignItems: 'center', justifyContent: 'center',
  },
  avatar: {
    width: 36, height: 36, borderRadius: 18, borderWidth: 1,
    alignItems: 'center', justifyContent: 'center',
  },
  body: { paddingHorizontal: SPACING.lg, paddingTop: SPACING.lg, paddingBottom: SPACING.xxxl },
  search: {
    flexDirection: 'row', alignItems: 'center', gap: SPACING.sm,
    borderWidth: 1, borderRadius: RADIUS.md, paddingHorizontal: 12, paddingVertical: 10,
    marginBottom: SPACING.lg,
  },
  searchInput: { flex: 1, fontSize: 14 },
  pillsWrap: { height: 44, marginBottom: SPACING.lg },
  pillsRow: { gap: SPACING.sm, paddingRight: SPACING.lg, alignItems: 'center' },
  pill: {
    borderWidth: 1, borderRadius: RADIUS.pill, paddingHorizontal: 14, paddingVertical: 8,
    flexShrink: 0, height: 36, justifyContent: 'center',
  },
  sectionHeader: {
    flexDirection: 'row', justifyContent: 'space-between', alignItems: 'baseline',
    marginTop: SPACING.md, marginBottom: SPACING.md,
  },
  hscroll: { gap: SPACING.md, paddingRight: SPACING.lg, paddingBottom: 4 },
  miniCard: {
    minWidth: 180, borderWidth: 1, borderRadius: RADIUS.md, padding: 14,
  },
  grid: { gap: SPACING.md },
  card: {
    borderWidth: 1, borderRadius: RADIUS.md, padding: 16, paddingTop: 22,
    position: 'relative',
  },
  docTab: {
    position: 'absolute', top: 0, left: 16, paddingHorizontal: 8, paddingVertical: 3,
    borderBottomLeftRadius: 4, borderBottomRightRadius: 4,
  },
  starBtn: { position: 'absolute', top: 12, right: 12 },
  cardHeader: { flexDirection: 'row', alignItems: 'center', gap: SPACING.sm, marginBottom: 8, marginTop: 4 },
  cardLogo: { width: 22, height: 22 },
  cardFoot: {
    flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center',
    marginTop: SPACING.md,
  },
  empty: {
    alignItems: 'center', paddingVertical: SPACING.xxxl,
  },
});
