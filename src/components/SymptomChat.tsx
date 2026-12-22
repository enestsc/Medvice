import { AppHeader } from "@/components/AppHeader";
import { useState, useRef, useEffect } from "react";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Alert, AlertDescription } from "@/components/ui/alert";
import {
  Send,
  Bot,
  User,
  Loader2,
  AlertTriangle,
  ArrowLeft,
} from "lucide-react";

import { createSession, assessmentInitial, chatSend } from "@/lib/gpt-api";
import { supabase } from "@/integrations/supabase/client";

interface ChatMessage {
  id: string;
  type: "user" | "assistant";
  content: string;
  timestamp: Date;
}

interface PatientData {
  name: string;
  age: string;          // formdan string gelebilir
  gender: string;
  symptoms: string;
  duration: string;
  additionalInfo: string;
}

interface SymptomChatProps {
  patientData: PatientData;
  onBack: () => void;
}

export const SymptomChat = ({ patientData, onBack }: SymptomChatProps) => {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [inputMessage, setInputMessage] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const listRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  // yeni mesaj gelince scroll en alta
  useEffect(() => {
    const list = listRef.current;
    if (list) list.scrollTop = list.scrollHeight;
  }, [messages, isLoading]);

  // AI cevabı geldikten sonra input alanına otomatik focus
  useEffect(() => {
    if (!isLoading && messages.length > 0) {
      // Son mesaj assistant tarafından gönderilmişse ve loading bitmişse focus yap
      const lastMessage = messages[messages.length - 1];
      if (lastMessage.type === "assistant") {
        setTimeout(() => {
          inputRef.current?.focus();
        }, 100); // Kısa bir gecikme ile focus yap
      }
    }
  }, [isLoading, messages]);

  // 1) session yoksa oluştur, 2) backend’den ilk mesajı çek
  useEffect(() => {
    const bootstrap = async () => {
      try {
        setIsLoading(true);
        setError(null);

        // localStorage’da sid yoksa oluştur (gpt-api zaten handle ediyor ama burada da garanti altına alıyoruz)
        if (!localStorage.getItem("sid")) {
          await createSession();
        }

        // backend promptları belirler; ham form verisini gönderiyoruz
        const initial = await assessmentInitial({
          name: patientData.name?.trim() || undefined,
          age: Number.parseInt(patientData.age) || undefined,
          gender: patientData.gender || undefined,
          symptoms: patientData.symptoms || undefined,
          duration: patientData.duration || undefined,
          extra_notes: patientData.additionalInfo || undefined,
        });

        setMessages([
          {
            id: Date.now().toString(),
            type: "assistant",
            content: initial.content,
            timestamp: new Date(),
          },
        ]);
        
        // İlk mesaj geldikten sonra input alanına focus yap
        setTimeout(() => {
          inputRef.current?.focus();
        }, 200);
      } catch (e: any) {
        console.error(e);
        setError(
          e?.message || "Sohbet başlatılırken bir hata oluştu. Lütfen tekrar deneyin."
        );
      } finally {
        setIsLoading(false);
      }
    };

    bootstrap();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [patientData]);

  // Kullanıcı mesajını Supabase'e kaydet
  const saveUserMessage = async (message: string) => {
    if (!supabase) return;
    try {
      await supabase
        .from('chat_messages')
        .insert([{ user_message: message }]);
    } catch (error) {
      console.error('Mesaj kaydedilirken hata:', error);
    }
  };

  const sendMessage = async () => {
    if (!inputMessage.trim() || isLoading) return;

    const userMessage: ChatMessage = {
      id: Date.now().toString(),
      type: "user",
      content: inputMessage.trim(),
      timestamp: new Date(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setInputMessage("");
    setIsLoading(true);
    setError(null);

    // Kullanıcı mesajını Supabase'e kaydet
    await saveUserMessage(userMessage.content);

    try {
      // gpt-api chatSend session’ı içeriden yönetir
      const res = await chatSend(userMessage.content);

      const assistant: ChatMessage = {
        id: (Date.now() + 1).toString(),
        type: "assistant",
        content: res.content,
        timestamp: new Date(),
      };

      if (res.auto_expert && res.expert) {
        const expertMsg: ChatMessage = {
          id: (Date.now() + 2).toString(),
          type: "assistant",
          content: res.expert,
          timestamp: new Date(),
        };
        setMessages((prev) => [...prev, assistant, expertMsg]);
      } else {
        setMessages((prev) => [...prev, assistant]);
      }
    } catch (e: any) {
      console.error(e);
      setError(e?.message || "Mesaj gönderilirken bir hata oluştu.");
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-primary-light via-background to-accent-light">
      <AppHeader>
        <Button variant="ghost" onClick={onBack} className="gap-2 text-muted-foreground hover:text-foreground">
          <ArrowLeft className="w-4 h-4" />
          Geri Dön
        </Button>
      </AppHeader>

      <div className="container mx-auto px-4 py-6">
        <div className="max-w-4xl mx-auto">
          <h1 className="mb-3 text-2xl font-bold text-foreground">AI Sağlık Danışmanı</h1>

          {/* Patient Summary */}
          <details className="mb-4 rounded-xl border border-border bg-card px-4 py-3 text-sm">
            <summary className="cursor-pointer font-medium text-foreground">
              Hasta özeti: {patientData.age} yaş, {patientData.gender}, {patientData.duration}
            </summary>
            <p className="mt-2">
              <span className="font-medium">Ana şikayet:</span> {patientData.symptoms}
            </p>
            {patientData.additionalInfo && (
              <p className="mt-1">
                <span className="font-medium">Ek bilgiler:</span> {patientData.additionalInfo}
              </p>
            )}
          </details>

          {/* Chat Messages */}
          <Card className="mb-4 h-[60vh] min-h-[360px]">
            <CardContent className="p-0 h-full">
              <div
                ref={listRef}
                role="log"
                aria-live="polite"
                aria-label="Sohbet mesajları"
                tabIndex={0}
                className="h-full overflow-y-auto p-4 space-y-4"
              >
                {messages.length === 0 && isLoading && (
                  <div className="flex items-center justify-center h-full">
                    <div className="text-center">
                      <Loader2 className="w-8 h-8 animate-spin mx-auto mb-2 text-primary" />
                      <p className="text-muted-foreground">AI danışmanı hazırlanıyor...</p>
                    </div>
                  </div>
                )}

                {messages.map((message) => (
                  <div
                    key={message.id}
                    className={`flex gap-3 ${
                      message.type === "user" ? "justify-end" : "justify-start"
                    }`}
                  >
                    <div
                      className={`flex gap-3 max-w-[80%] ${
                        message.type === "user" ? "flex-row-reverse" : "flex-row"
                      }`}
                    >
                      <div
                        className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${
                          message.type === "user"
                            ? "bg-primary text-primary-foreground"
                            : "bg-muted text-muted-foreground"
                        }`}
                      >
                        {message.type === "user" ? (
                          <User className="w-4 h-4" />
                        ) : (
                          <Bot className="w-4 h-4" />
                        )}
                      </div>
                      <div
                        className={`rounded-lg p-3 ${
                          message.type === "user"
                            ? "bg-primary text-primary-foreground"
                            : "bg-muted"
                        }`}
                      >
                        <div className="whitespace-pre-wrap text-sm">
                          {message.content}
                        </div>
                        <div
                          className={`text-xs mt-1 ${
                            message.type === "user"
                              ? "text-primary-foreground/70"
                              : "text-muted-foreground"
                          }`}
                        >
                          {message.timestamp.toLocaleTimeString("tr-TR", {
                            hour: "2-digit",
                            minute: "2-digit",
                          })}
                        </div>
                      </div>
                    </div>
                  </div>
                ))}

                {isLoading && messages.length > 0 && (
                  <div className="flex gap-3 justify-start">
                    <div className="flex gap-3 max-w-[80%]">
                      <div className="flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center bg-muted text-muted-foreground">
                        <Bot className="w-4 h-4" />
                      </div>
                      <div className="rounded-lg p-3 bg-muted">
                        <div className="flex items-center gap-2">
                          <Loader2 className="w-4 h-4 animate-spin" />
                          <span className="text-sm text-muted-foreground">Yazıyor...</span>
                        </div>
                      </div>
                    </div>
                  </div>
                )}

              </div>
            </CardContent>
          </Card>

          {/* Error Display */}
          {error && (
            <Alert variant="destructive" className="mb-4">
              <AlertTriangle className="h-4 w-4" />
              <AlertDescription>{error}</AlertDescription>
            </Alert>
          )}

          {/* Message Input */}
          <div className="flex gap-2">
            <Input
              aria-label="Mesajınız"
              ref={inputRef}
              value={inputMessage}
              onChange={(e) => setInputMessage(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Sorunuzu yazın... (Enter ile gönder)"
              disabled={isLoading}
              className="flex-1"
            />
            <Button aria-label="Gönder" onClick={sendMessage} disabled={!inputMessage.trim() || isLoading} size="icon">
              {isLoading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Send className="w-4 h-4" />}
            </Button>
          </div>

          {/* Important Notice */}
          <Alert className="mt-4">
            <AlertTriangle className="h-4 w-4" />
            <AlertDescription>
              Bu sohbet yalnızca bilgilendirme amaçlıdır ve doktor muayenesinin yerini tutmaz.
              Kesin tanı ve tedavi için mutlaka bir hekime başvurunuz.
            </AlertDescription>
          </Alert>
        </div>
      </div>
    </div>
  );
};