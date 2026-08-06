import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { View, Text, StyleSheet, TouchableOpacity, ScrollView, ActivityIndicator,
  TextInput, FlatList, LayoutChangeEvent, Animated, Linking } from 'react-native';
import { SafeAreaView, useSafeAreaInsets } from 'react-native-safe-area-context';
import { Feather } from '@expo/vector-icons';
import { useLocalSearchParams, useRouter } from 'expo-router';
import { Image } from 'expo-image';
import Markdown from 'react-native-markdown-display';
import * as Clipboard from 'expo-clipboard';
import * as Haptics from 'expo-haptics';
import BottomSheet, { BottomSheetBackdrop, BottomSheetView } from '@gorhom/bottom-sheet';
import { KeyboardAwareScrollView } from 'react-native-keyboard-controller';

import { useTheme } from '@/src/theme/ThemeProvider';
import { FONTS, SPACING, RADIUS } from '@/src/theme/tokens';
import { api, DocFull, ChatMessage } from '@/src/api/client';

export default function DocViewer() {
  const { slug } = useLocalSearchParams<{ slug: string }>();
  const { theme } = useTheme();
  const insets = useSafeAreaInsets();
  const router = useRouter();

  const [doc, setDoc] = useState<DocFull | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [highlightId, setHighlightId] = useState<string | null>(null);
  const highlightAnim = useRef(new Animated.Value(0)).current;

  const scrollRef = useRef<ScrollView>(null);
  const sectionOffsets = useRef<Record<string, number>>({});

  const tocSheetRef = useRef<BottomSheet>(null);
  const chatSheetRef = useRef<BottomSheet>(null);

  useEffect(() => {
    (async () => {
      try {
        const d = await api.getDoc(String(slug));
        setDoc(d);
      } catch (e: any) {
        setError(e?.message ?? 'Failed to load doc');
      } finally {
        setLoading(false);
      }
    })();
  }, [slug]);

  const scrollToSection = useCallback((id: string) => {
    const y = sectionOffsets.current[id];
    if (typeof y === 'number' && scrollRef.current) {
      scrollRef.current.scrollTo({ y: Math.max(0, y - 16), animated: true });
      Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Medium);
      setHighlightId(id);
      Animated.sequence([
        Animated.timing(highlightAnim, { toValue: 1, duration: 200, useNativeDriver: false }),
        Animated.delay(900),
        Animated.timing(highlightAnim, { toValue: 0, duration: 400, useNativeDriver: false }),
      ]).start(() => setHighlightId(null));
    }
  }, [highlightAnim]);

  if (loading) {
    return (
      <SafeAreaView style={[styles.safe, { backgroundColor: theme.bg }]} edges={['top']}>
        <View style={{ flex: 1, alignItems: 'center', justifyContent: 'center' }}>
          <ActivityIndicator color={theme.brand} />
        </View>
      </SafeAreaView>
    );
  }

  if (error || !doc) {
    return (
      <SafeAreaView style={[styles.safe, { backgroundColor: theme.bg }]} edges={['top']}>
        <View style={{ flex: 1, alignItems: 'center', justifyContent: 'center', padding: SPACING.xl }}>
          <Feather name="alert-circle" size={28} color={theme.textMuted} />
          <Text style={{ color: theme.textSecondary, marginTop: SPACING.md, fontFamily: FONTS.body }}>
            {error ?? 'Doc not found'}
          </Text>
          <TouchableOpacity
            onPress={() => router.back()}
            style={{ marginTop: SPACING.lg, paddingHorizontal: 16, paddingVertical: 10, backgroundColor: theme.brand, borderRadius: RADIUS.md }}
            testID="back-to-dashboard-btn"
          >
            <Text style={{ color: theme.brandInk, fontFamily: FONTS.bodyBold }}>Back</Text>
          </TouchableOpacity>
        </View>
      </SafeAreaView>
    );
  }

  return (
    <SafeAreaView style={[styles.safe, { backgroundColor: theme.bg }]} edges={['top']}>
      {/* Header */}
      <View style={[styles.header, { borderColor: theme.border }]}>
        <TouchableOpacity
          onPress={() => router.back()}
          style={[styles.iconBtn, { backgroundColor: theme.surface, borderColor: theme.border }]}
          testID="back-btn"
        >
          <Feather name="arrow-left" size={16} color={theme.textSecondary} />
        </TouchableOpacity>
        <View style={styles.crumb}>
          <Image source={{ uri: doc.logo_url }} style={styles.crumbLogo} contentFit="contain" />
          <Text style={{ color: theme.textMuted, fontFamily: FONTS.body, fontSize: 13 }}>
            {doc.category_label} /{' '}
          </Text>
          <Text style={{ color: theme.text, fontFamily: FONTS.bodyBold, fontSize: 13 }}>{doc.name}</Text>
        </View>
        <TouchableOpacity
          onPress={() => tocSheetRef.current?.expand()}
          style={[styles.iconBtn, { backgroundColor: theme.surface, borderColor: theme.border }]}
          testID="toc-btn"
        >
          <Feather name="list" size={16} color={theme.textSecondary} />
        </TouchableOpacity>
      </View>

      <ScrollView
        ref={scrollRef}
        style={{ flex: 1 }}
        contentContainerStyle={{ paddingHorizontal: SPACING.xl, paddingTop: SPACING.lg, paddingBottom: 160 }}
        showsVerticalScrollIndicator={false}
      >
        <Text style={{ color: theme.link, fontFamily: FONTS.mono, fontSize: 12, marginBottom: 4 }}>
          {doc.source_url.replace(/^https?:\/\//, '').split('/')[0]}
        </Text>
        <Text style={{ color: theme.text, fontFamily: FONTS.displayBold, fontSize: 30, marginBottom: 8, letterSpacing: -0.5 }}>
          {doc.name}
        </Text>
        <View style={styles.tagsRow}>
          <View style={[styles.tag, { borderColor: theme.border }]}>
            <Text style={{ color: theme.textSecondary, fontFamily: FONTS.mono, fontSize: 11 }}>{doc.tag}</Text>
          </View>
          <View style={[styles.tag, { borderColor: theme.border }]}>
            <Text style={{ color: theme.textSecondary, fontFamily: FONTS.mono, fontSize: 11 }}>
              {doc.category_label}
            </Text>
          </View>
        </View>

        {doc.sections.map(section => (
          <SectionBlock
            key={section.id}
            section={section}
            theme={theme}
            highlighted={highlightId === section.id}
            highlightAnim={highlightAnim}
            onLayout={(y) => { sectionOffsets.current[section.id] = y; }}
          />
        ))}
      </ScrollView>

      {/* Floating chat button */}
      <TouchableOpacity
        testID="ai-chat-fab"
        onPress={() => {
          Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Medium);
          chatSheetRef.current?.expand();
        }}
        style={[
          styles.fab,
          { backgroundColor: theme.brand, bottom: insets.bottom + 20 },
        ]}
      >
        <Feather name="message-circle" size={20} color={theme.brandInk} />
        <Text style={{ color: theme.brandInk, fontFamily: FONTS.bodyBold, fontSize: 14 }}>Ask AI</Text>
      </TouchableOpacity>

      {/* TOC bottom sheet */}
      <TocSheet
        ref={tocSheetRef}
        sections={doc.sections}
        theme={theme}
        onSelect={(id) => {
          tocSheetRef.current?.close();
          setTimeout(() => scrollToSection(id), 250);
        }}
      />

      {/* Chat bottom sheet */}
      <ChatSheet
        ref={chatSheetRef}
        slug={doc.slug}
        docName={doc.name}
        docTag={doc.tag}
        theme={theme}
        onJump={(sectionId) => scrollToSection(sectionId)}
      />
    </SafeAreaView>
  );
}

// ---------- Section block with highlight animation ----------
function SectionBlock({ section, theme, highlighted, highlightAnim, onLayout }: any) {
  const styles = markdownStyles(theme);
  const bgColor = highlighted
    ? highlightAnim.interpolate({
        inputRange: [0, 1],
        outputRange: ['rgba(255,203,60,0)', theme.highlight],
      })
    : 'transparent';

  return (
    <Animated.View
      testID={`section-block-${section.id}`}
      onLayout={(e: LayoutChangeEvent) => onLayout(e.nativeEvent.layout.y)}
      style={[
        styles.sectionWrap,
        highlighted && { borderLeftWidth: 3, borderLeftColor: theme.brand, paddingLeft: 12 },
        { backgroundColor: bgColor as any },
      ]}
    >
      <Text style={styles.h2}>{section.title}</Text>
      <Markdown
        style={styles.md}
        rules={{
          fence: (node: any, _c: any, _p: any, styles: any) => (
            <CodeBlock key={node.key} code={node.content} theme={theme} />
          ),
          code_block: (node: any) => (
            <CodeBlock key={node.key} code={node.content} theme={theme} />
          ),
        }}
      >
        {section.content}
      </Markdown>
      {section.source_url && (
        <TouchableOpacity
          testID={`section-source-${section.id}`}
          onPress={() => Linking.openURL(section.source_url)}
          style={[styles.sourceChip, { borderColor: theme.border }]}
        >
          <Feather name="external-link" size={11} color={theme.textMuted} />
          <Text style={{ color: theme.textMuted, fontFamily: FONTS.mono, fontSize: 11 }} numberOfLines={1}>
            {String(section.source_url).replace(/^https?:\/\//, '')}
          </Text>
        </TouchableOpacity>
      )}
    </Animated.View>
  );
}

function CodeBlock({ code, theme }: { code: string; theme: any }) {
  const [copied, setCopied] = useState(false);
  const copy = async () => {
    await Clipboard.setStringAsync(code);
    Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success);
    setCopied(true);
    setTimeout(() => setCopied(false), 1400);
  };
  return (
    <View style={[cbStyles.wrap, { backgroundColor: theme.codeBg, borderColor: theme.border }]}>
      <TouchableOpacity onPress={copy} style={[cbStyles.copy, { borderColor: theme.border }]} testID="copy-code-btn">
        <Feather name={copied ? 'check' : 'copy'} size={12} color={copied ? theme.brand : theme.textMuted} />
        <Text style={{ color: copied ? theme.brand : theme.textMuted, fontFamily: FONTS.mono, fontSize: 10 }}>
          {copied ? 'copied' : 'copy'}
        </Text>
      </TouchableOpacity>
      <ScrollView horizontal showsHorizontalScrollIndicator={false}>
        <Text style={{ color: theme.codeText, fontFamily: FONTS.mono, fontSize: 12.5, lineHeight: 20 }}>
          {code.replace(/\n$/, '')}
        </Text>
      </ScrollView>
    </View>
  );
}

// ---------- TOC bottom sheet ----------
const TocSheet = React.forwardRef<BottomSheet, any>(({ sections, theme, onSelect }, ref) => {
  const snaps = useMemo(() => ['50%', '80%'], []);
  const renderBackdrop = useCallback(
    (props: any) => <BottomSheetBackdrop {...props} appearsOnIndex={0} disappearsOnIndex={-1} opacity={0.6} />,
    [],
  );
  return (
    <BottomSheet
      ref={ref}
      index={-1}
      snapPoints={snaps}
      enablePanDownToClose
      backdropComponent={renderBackdrop}
      backgroundStyle={{ backgroundColor: theme.surface }}
      handleIndicatorStyle={{ backgroundColor: theme.textMuted }}
    >
      <BottomSheetView style={{ padding: SPACING.xl }}>
        <Text style={{ color: theme.textMuted, fontFamily: FONTS.mono, fontSize: 11, letterSpacing: 0.7, marginBottom: SPACING.md, textTransform: 'uppercase' }}>
          On this page
        </Text>
        {sections.map((s: any, i: number) => (
          <TouchableOpacity
            key={s.id}
            testID={`toc-item-${s.id}`}
            onPress={() => onSelect(s.id)}
            style={{ paddingVertical: 12, borderTopWidth: i === 0 ? 0 : 1, borderColor: theme.border, flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between' }}
          >
            <Text style={{ color: theme.text, fontFamily: FONTS.bodyMed, fontSize: 15 }}>{s.title}</Text>
            <Feather name="chevron-right" size={16} color={theme.textMuted} />
          </TouchableOpacity>
        ))}
      </BottomSheetView>
    </BottomSheet>
  );
});
TocSheet.displayName = 'TocSheet';

// ---------- Chat bottom sheet ----------
const ChatSheet = React.forwardRef<BottomSheet, any>(({ slug, docName, docTag, theme, onJump }, ref) => {
  const snaps = useMemo(() => ['70%', '92%'], []);
  const [sessionId] = useState(() => `sess-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState('');
  const [sending, setSending] = useState(false);
  const listRef = useRef<FlatList>(null);

  const renderBackdrop = useCallback(
    (props: any) => <BottomSheetBackdrop {...props} appearsOnIndex={0} disappearsOnIndex={-1} opacity={0.5} />,
    [],
  );

  const send = async () => {
    const text = input.trim();
    if (!text || sending) return;
    setSending(true);
    // optimistic user message
    const localUser: ChatMessage = {
      id: `local-${Date.now()}`,
      role: 'user',
      content: text,
      source: null,
      created_at: new Date().toISOString(),
    };
    setMessages(m => [...m, localUser]);
    setInput('');
    try {
      const aiMsg = await api.sendChat(slug, sessionId, text);
      setMessages(m => [...m, aiMsg]);
      setTimeout(() => listRef.current?.scrollToEnd({ animated: true }), 60);
    } catch (e: any) {
      setMessages(m => [
        ...m,
        {
          id: `err-${Date.now()}`, role: 'assistant',
          content: `Sorry — ${e?.message ?? 'the AI is unreachable right now.'}`,
          source: null, created_at: new Date().toISOString(),
        } as ChatMessage,
      ]);
    } finally {
      setSending(false);
    }
  };

  return (
    <BottomSheet
      ref={ref}
      index={-1}
      snapPoints={snaps}
      enablePanDownToClose
      keyboardBehavior="interactive"
      keyboardBlurBehavior="restore"
      android_keyboardInputMode="adjustResize"
      backdropComponent={renderBackdrop}
      backgroundStyle={{ backgroundColor: theme.surface }}
      handleIndicatorStyle={{ backgroundColor: theme.textMuted }}
    >
      <BottomSheetView style={{ flex: 1 }}>
        {/* Head */}
        <View style={{ paddingHorizontal: SPACING.xl, paddingBottom: SPACING.md, flexDirection: 'row', alignItems: 'center', gap: 8, borderBottomWidth: 1, borderColor: theme.border, paddingTop: 4 }}>
          <View style={{ width: 8, height: 8, borderRadius: 4, backgroundColor: '#7fd4a8' }} />
          <View style={{ flex: 1 }}>
            <Text style={{ color: theme.text, fontFamily: FONTS.bodyBold, fontSize: 14 }}>Ask about this doc</Text>
            <Text style={{ color: theme.textMuted, fontFamily: FONTS.mono, fontSize: 11 }}>Scoped to {docName} · {docTag}</Text>
          </View>
        </View>

        {/* Messages */}
        <FlatList
          ref={listRef}
          data={messages}
          keyExtractor={m => m.id}
          contentContainerStyle={{ padding: SPACING.lg, gap: SPACING.md, flexGrow: 1 }}
          ListEmptyComponent={
            <View style={{ paddingVertical: SPACING.xxl, alignItems: 'center' }}>
              <Feather name="message-square" size={24} color={theme.textMuted} />
              <Text style={{ color: theme.textMuted, marginTop: SPACING.sm, fontFamily: FONTS.body, textAlign: 'center', fontSize: 13 }}>
                Ask any question about {docName}.{'\n'}Answers come only from this doc's excerpts.
              </Text>
            </View>
          }
          renderItem={({ item }) => (
            <View
              testID={`chat-msg-${item.role}`}
              style={[
                cStyles.msg,
                item.role === 'user'
                  ? { alignSelf: 'flex-end', backgroundColor: theme.surfaceRaised, borderColor: theme.border }
                  : { alignSelf: 'flex-start', backgroundColor: theme.bg, borderColor: theme.borderSoft },
              ]}
            >
              <Text style={{ color: theme.text, fontFamily: FONTS.body, fontSize: 14, lineHeight: 20 }}>
                {item.content}
              </Text>
              {item.role === 'assistant' && item.source && (
                <TouchableOpacity
                  testID={`jump-to-source-${item.source.section_id}`}
                  onPress={() => onJump(item.source!.section_id)}
                  style={[cStyles.jumpChip, { borderColor: theme.brand }]}
                >
                  <Feather name="arrow-up-right" size={12} color={theme.brand} />
                  <Text style={{ color: theme.brand, fontFamily: FONTS.bodyBold, fontSize: 12 }}>
                    Jump to {item.source.section_title}
                  </Text>
                </TouchableOpacity>
              )}
            </View>
          )}
        />

        {/* Input row */}
        <View style={{ flexDirection: 'row', gap: 8, padding: SPACING.md, borderTopWidth: 1, borderColor: theme.border }}>
          <TextInput
            testID="chat-input"
            value={input}
            onChangeText={setInput}
            placeholder="Ask a question about this doc…"
            placeholderTextColor={theme.textMuted}
            onSubmitEditing={send}
            returnKeyType="send"
            style={{
              flex: 1, backgroundColor: theme.surfaceRaised, borderWidth: 1, borderColor: theme.border,
              borderRadius: RADIUS.md, paddingHorizontal: 12, paddingVertical: 10, color: theme.text,
              fontFamily: FONTS.body, fontSize: 14,
            }}
          />
          <TouchableOpacity
            testID="chat-send-btn"
            onPress={send}
            disabled={sending}
            style={{
              width: 44, height: 44, borderRadius: RADIUS.md, backgroundColor: theme.brand,
              alignItems: 'center', justifyContent: 'center', opacity: sending ? 0.7 : 1,
            }}
          >
            {sending ? (
              <ActivityIndicator color={theme.brandInk} />
            ) : (
              <Feather name="send" size={16} color={theme.brandInk} />
            )}
          </TouchableOpacity>
        </View>
      </BottomSheetView>
    </BottomSheet>
  );
});
ChatSheet.displayName = 'ChatSheet';

// ---------- styles ----------
const styles = StyleSheet.create({
  safe: { flex: 1 },
  header: {
    height: 56, borderBottomWidth: 1,
    flexDirection: 'row', alignItems: 'center', gap: SPACING.md,
    paddingHorizontal: SPACING.lg,
  },
  crumb: { flex: 1, flexDirection: 'row', alignItems: 'center', gap: 6, overflow: 'hidden' },
  crumbLogo: { width: 18, height: 18 },
  iconBtn: {
    width: 36, height: 36, borderRadius: RADIUS.md, borderWidth: 1,
    alignItems: 'center', justifyContent: 'center',
  },
  tagsRow: { flexDirection: 'row', gap: SPACING.sm, marginBottom: SPACING.lg },
  tag: { borderWidth: 1, borderRadius: RADIUS.pill, paddingHorizontal: 10, paddingVertical: 4 },
  fab: {
    position: 'absolute', right: SPACING.lg,
    paddingHorizontal: 18, paddingVertical: 12, borderRadius: RADIUS.pill,
    flexDirection: 'row', alignItems: 'center', gap: 8,
    shadowColor: '#000', shadowOpacity: 0.25, shadowRadius: 12, shadowOffset: { width: 0, height: 4 }, elevation: 6,
  },
});

const cbStyles = StyleSheet.create({
  wrap: {
    borderWidth: 1, borderRadius: RADIUS.md, padding: 14, paddingRight: 60, marginVertical: 10,
    position: 'relative',
  },
  copy: {
    position: 'absolute', top: 8, right: 8,
    flexDirection: 'row', alignItems: 'center', gap: 4,
    borderWidth: 1, paddingHorizontal: 8, paddingVertical: 4, borderRadius: RADIUS.sm,
  },
});

const cStyles = StyleSheet.create({
  msg: { maxWidth: '92%', borderWidth: 1, borderRadius: 14, padding: 12 },
  jumpChip: {
    alignSelf: 'flex-start', marginTop: 10,
    flexDirection: 'row', alignItems: 'center', gap: 5,
    borderWidth: 1, borderRadius: RADIUS.pill, paddingHorizontal: 10, paddingVertical: 5,
  },
});

function markdownStyles(theme: any) {
  return StyleSheet.create({
    sectionWrap: { marginBottom: SPACING.xl, borderRadius: RADIUS.sm, paddingVertical: 4 },
    sourceChip: {
      flexDirection: 'row' as const, alignItems: 'center' as const, gap: 5,
      borderWidth: 1, borderRadius: RADIUS.pill,
      paddingHorizontal: 10, paddingVertical: 4,
      alignSelf: 'flex-start' as const, marginTop: 4, maxWidth: '100%' as const,
    },
    h2: {
      color: theme.text, fontFamily: FONTS.displayBold, fontSize: 20,
      marginTop: SPACING.md, marginBottom: SPACING.sm, letterSpacing: -0.3,
    },
    md: {
      body: { color: theme.textSecondary, fontFamily: FONTS.body, fontSize: 15, lineHeight: 24 },
      paragraph: { color: theme.textSecondary, fontFamily: FONTS.body, fontSize: 15, lineHeight: 24, marginTop: 0, marginBottom: 12 },
      strong: { color: theme.text, fontFamily: FONTS.bodyBold },
      em: { fontStyle: 'italic' as const },
      link: { color: theme.link, textDecorationLine: 'underline' as const },
      code_inline: {
        backgroundColor: theme.surface, color: theme.brand,
        fontFamily: FONTS.mono, fontSize: 13, paddingHorizontal: 5, paddingVertical: 1, borderRadius: 4,
      },
      list_item: { color: theme.textSecondary, fontFamily: FONTS.body, fontSize: 15, lineHeight: 24 },
      bullet_list: { marginBottom: 12 },
      ordered_list: { marginBottom: 12 },
      heading3: { color: theme.text, fontFamily: FONTS.displayBold, fontSize: 16, marginTop: 12, marginBottom: 6 },
    },
  });
}
