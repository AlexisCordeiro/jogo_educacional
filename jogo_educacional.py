# jogo_educacional.py — Jogo Educacional de Lógica e Matemática
# Escola Mynds | Taubaté-SP | Atividade Extensionista III – UNINTER

import pygame
import random
import sys
import math

pygame.init()
LARGURA, ALTURA = 960, 720
tela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("Jogo Educacional - Lógica e Matemática")

# Cores Vibrantes (Estilo Moderno/Material)
BRANCO = (255, 255, 255)
PRETO = (0, 0, 0)
BACKGROUND_TOP = (41, 128, 185)    # Azul Suave
BACKGROUND_BOTTOM = (44, 62, 80)   # Azul Escuro Escuro
ACCENT_COLOR = (241, 196, 15)      # Amarelo/Dourado

COR_PRIMARIA = (52, 152, 219)
COR_SECUNDARIA = (155, 89, 182)

VERDE_SUCESSO = (46, 204, 113)
VERMELHO_ERRO = (231, 76, 60)

TEXTO_CLARO = (236, 240, 241)
TEXTO_ESCURO = (44, 62, 80)

# Para uso do alpha precisaremos criar surface rgba
BG_CARD = (255, 255, 255, 240) 

PADDING = 30
RADIUS = 20

# Fontes (usando freetype ou tentar carregar system fonts melhores)
try:
    fonte_titulo = pygame.font.SysFont("Trebuchet MS", 56, bold=True)
    fonte_subtitulo = pygame.font.SysFont("Trebuchet MS", 28, bold=True)
    fonte_media = pygame.font.SysFont("Trebuchet MS", 48, bold=True)
    fonte_pequena = pygame.font.SysFont("Trebuchet MS", 22)
    fonte_mono = pygame.font.SysFont("Courier New", 54, bold=True)
except:
    fonte_titulo = pygame.font.Font(None, 64)
    fonte_subtitulo = pygame.font.Font(None, 36)
    fonte_media = pygame.font.Font(None, 54)
    fonte_pequena = pygame.font.Font(None, 28)
    fonte_mono = pygame.font.Font(None, 64)

# Variáveis globais para animação
particulas = []
tempo_inicio = pygame.time.get_ticks()

def clamp(x, a, b):
    return max(a, min(x, b))

def criar_fundo_dinamico(surface, tempo):
    """Cria um fundo com gradiente animado suave"""
    r1 = BACKGROUND_TOP[0] + int(math.sin(tempo * 0.001) * 10)
    g1 = BACKGROUND_TOP[1] + int(math.cos(tempo * 0.0015) * 10)
    b1 = BACKGROUND_TOP[2]
    
    r2 = BACKGROUND_BOTTOM[0]
    g2 = BACKGROUND_BOTTOM[1] + int(math.sin(tempo * 0.002) * 15)
    b2 = BACKGROUND_BOTTOM[2]
    
    for y in range(ALTURA):
        t = y / max(1, ALTURA - 1)
        # Interpolacao
        r = r1 + (r2 - r1) * t
        g = g1 + (g2 - g1) * t
        b = b1 + (b2 - b1) * t
        pygame.draw.line(surface, (clamp(r,0,255), clamp(g,0,255), clamp(b,0,255)), (0, y), (LARGURA, y))

def criar_particula(x, y, cor, texto=None):
    vx = random.uniform(-4, 4)
    vy = random.uniform(-8, -2)
    life = random.randint(30, 60)
    particulas.append({'x': x, 'y': y, 'vx': vx, 'vy': vy, 'life': life, 'max_life': life, 'cor': cor, 'texto': texto})

def atualizar_e_desenhar_particulas(surface):
    for p in particulas[:]:
        p['x'] += p['vx']
        p['y'] += p['vy']
        p['vy'] += 0.3 # gravidade
        p['life'] -= 1
        
        alpha = int((p['life'] / p['max_life']) * 255)
        
        if p['texto']:
            texto_surf = fonte_pequena.render(p['texto'], True, p['cor'])
            texto_surf.set_alpha(alpha)
            surface.blit(texto_surf, (int(p['x']), int(p['y'])))
        else:
            surf_circle = pygame.Surface((10, 10), pygame.SRCALPHA)
            pygame.draw.circle(surf_circle, (*p['cor'][:3], alpha), (5, 5), 5)
            surface.blit(surf_circle, (int(p['x'])-5, int(p['y'])-5))
            
        if p['life'] <= 0:
            particulas.remove(p)

def desenhar_rect_arredondado(surface, rect, cor, radius=RADIUS, sombra=False):
    x, y, w, h = rect
    
    if sombra:
        sombra_surf = pygame.Surface((w + 10, h + 10), pygame.SRCALPHA)
        pygame.draw.rect(sombra_surf, (0, 0, 0, 40), (0, 0, w, h), border_radius=radius)
        surface.blit(sombra_surf, (x + 5, y + 5))

    shape_surf = pygame.Surface((w, h), pygame.SRCALPHA)
    alpha = cor[3] if len(cor) == 4 else 255
    pygame.draw.rect(shape_surf, (*cor[:3], alpha), (0, 0, w, h), border_radius=radius)
    surface.blit(shape_surf, (x, y))

def gerar_questao(nivel):
    if nivel == 1:
        a, b = random.randint(1, 10), random.randint(1, 10)
        return f"{a} + {b}", a + b
    elif nivel == 2:
        a = random.randint(5, 20)
        b = random.randint(1, a)
        return f"{a} - {b}", a - b
    else:
        a, b = random.randint(2, 10), random.randint(2, 10)
        return f"{a} × {b}", a * b

def desenhar_tela(questao, resposta_usuario, feedback, feedback_cor, pontuacao, nivel, acertos, blink_on, tempo):
    # Fundo Animado
    criar_fundo_dinamico(tela, tempo)
    
    # ---------------- HEADER ----------------
    header_rect = (PADDING, PADDING, LARGURA - PADDING * 2, 120)
    desenhar_rect_arredondado(tela, header_rect, BG_CARD, radius=RADIUS, sombra=True)
    
    titulo = fonte_titulo.render("JOGO EDUCACIONAL", True, COR_PRIMARIA)
    tela.blit(titulo, (header_rect[0] + 30, header_rect[1] + 20))
    
    subt = fonte_pequena.render("Lógica e Matemática - Escola Mynds", True, TEXTO_ESCURO)
    tela.blit(subt, (header_rect[0] + 35, header_rect[1] + 75))
    
    # Nivel e Score
    nivel_txt = fonte_subtitulo.render(f"NÍVEL {nivel}", True, ACCENT_COLOR)
    tela.blit(nivel_txt, (header_rect[0] + header_rect[2] - nivel_txt.get_width() - 30, header_rect[1] + 25))
    
    score_txt = fonte_media.render(f"⭐ {pontuacao}", True, TEXTO_ESCURO)
    tela.blit(score_txt, (header_rect[0] + header_rect[2] - score_txt.get_width() - 30, header_rect[1] + 60))
    
    # ---------------- MAIN CONTENT ----------------
    main_y = header_rect[1] + header_rect[3] + PADDING
    main_h = ALTURA - main_y - PADDING - 40 # espaco pro footer
    
    left_w = int((LARGURA - PADDING*3) * 0.65)
    right_w = (LARGURA - PADDING*3) - left_w
    
    # CARD ESQUERDA - PERGUNTA
    card_q = (PADDING, main_y, left_w, main_h)
    desenhar_rect_arredondado(tela, card_q, BG_CARD, radius=RADIUS, sombra=True)
    
    q_label = fonte_subtitulo.render("RESOLVA A QUESTÃO", True, COR_SECUNDARIA)
    q_label_r = q_label.get_rect(center=(card_q[0] + card_q[2]//2, card_q[1] + 50))
    tela.blit(q_label, q_label_r)
    
    pergunta_surf = fonte_media.render(f"{questao} = ?", True, TEXTO_ESCURO)
    pergunta_rect = pergunta_surf.get_rect(center=(card_q[0] + card_q[2]//2, card_q[1] + 130))
    tela.blit(pergunta_surf, pergunta_rect)
    
    # Caixa de entrada
    input_w, input_h = 240, 90
    input_rect = pygame.Rect(card_q[0] + card_q[2]//2 - input_w//2, card_q[1] + 200, input_w, input_h)
    pygame.draw.rect(tela, TEXTO_CLARO, input_rect, border_radius=15)
    pygame.draw.rect(tela, COR_PRIMARIA, input_rect, width=4, border_radius=15)
    
    texto_mostrar = resposta_usuario if resposta_usuario else " "
    texto_surf = fonte_mono.render(texto_mostrar, True, TEXTO_ESCURO)
    texto_r = texto_surf.get_rect(center=input_rect.center)
    tela.blit(texto_surf, texto_r)
    
    if blink_on and len(resposta_usuario) < 5:
        cursor_x = texto_r.right + 2 if resposta_usuario else input_rect.centerx - 12
        pygame.draw.rect(tela, TEXTO_ESCURO, (cursor_x, input_rect.y + 20, 4, input_h - 40))
        
    hint_input = fonte_pequena.render("Digite a resposta e pressione ENTER", True, (120, 130, 140))
    tela.blit(hint_input, hint_input.get_rect(center=(card_q[0] + card_q[2]//2, card_q[1] + 320)))
    
    if feedback:
        feed_sz = math.sin(tempo*0.015)*3
        fb_surf = fonte_subtitulo.render(feedback, True, feedback_cor)
        fb_rect = fb_surf.get_rect(center=(card_q[0] + card_q[2]//2, card_q[1] + 380 + feed_sz))
        
        # Fundo do feedback
        bg_fb = pygame.Rect(fb_rect.x - 20, fb_rect.y - 10, fb_rect.w + 40, fb_rect.h + 20)
        desenhar_rect_arredondado(tela, (bg_fb.x, bg_fb.y, bg_fb.w, bg_fb.h), (255, 255, 255, 240), radius=20, sombra=True)
        tela.blit(fb_surf, fb_rect)
        
    # CARD DIREITA - STATUS
    card_st = (PADDING + left_w + PADDING, main_y, right_w, main_h)
    desenhar_rect_arredondado(tela, card_st, BG_CARD, radius=RADIUS, sombra=True)
    
    st_label = fonte_subtitulo.render("PROGRESSO", True, COR_SECUNDARIA)
    tela.blit(st_label, (card_st[0] + 30, card_st[1] + 40))
    
    meta = 3 if nivel < 3 else 0
    if meta > 0:
        prog_txt = fonte_pequena.render(f"{acertos} de {meta} certas", True, TEXTO_ESCURO)
        tela.blit(prog_txt, (card_st[0] + 30, card_st[1] + 90))
        
        # Barra progresso
        bar_w = card_st[2] - 60
        bar_bg = pygame.Rect(card_st[0] + 30, card_st[1] + 130, bar_w, 24)
        pygame.draw.rect(tela, TEXTO_CLARO, bar_bg, border_radius=12)
        
        progresso = acertos / meta
        if progresso > 0:
            bar_fill = pygame.Rect(card_st[0] + 30, card_st[1] + 130, int(bar_w * progresso), 24)
            pygame.draw.rect(tela, VERDE_SUCESSO, bar_fill, border_radius=12)
    else:
        venceu = fonte_pequena.render("Nível Máximo Atingido!", True, VERDE_SUCESSO)
        tela.blit(venceu, (card_st[0] + 30, card_st[1] + 90))
        
    # Controles Info
    ctrl_y = card_st[1] + 220
    ctrl_lbl = fonte_subtitulo.render("CONTROLES", True, COR_SECUNDARIA)
    tela.blit(ctrl_lbl, (card_st[0] + 30, ctrl_y))
    
    controles = [
        ("ENTER", "Confirmar"),
        ("BACKSPACE", "Apagar"),
        ("ESC", "Sair")
    ]
    for i, (key, desc) in enumerate(controles):
        ky = ctrl_y + 50 + (i * 45)
        # Tecla box
        k_surf = fonte_pequena.render(key, True, BRANCO)
        k_bg = pygame.Rect(card_st[0] + 30, ky, k_surf.get_width() + 20, 32)
        pygame.draw.rect(tela, (100, 116, 139), k_bg, border_radius=8)
        tela.blit(k_surf, (k_bg.x + 10, k_bg.y + 4))
        
        d_surf = fonte_pequena.render(f"- {desc}", True, TEXTO_ESCURO)
        tela.blit(d_surf, (k_bg.right + 15, ky + 4))

    # Desenhar particulas
    atualizar_e_desenhar_particulas(tela)
    
    # ---------------- FOOTER ----------------
    footer_txt = fonte_pequena.render("Responda rápido para treinar seu cérebro!", True, TEXTO_CLARO)
    tela.blit(footer_txt, footer_txt.get_rect(center=(LARGURA//2, ALTURA - 20)))
        
    pygame.display.flip()

def main():
    pontuacao, nivel, acertos = 0, 1, 0
    questao, resposta_correta = gerar_questao(nivel)
    resposta_usuario = ""
    feedback = ""
    feedback_cor = TEXTO_ESCURO
    feedback_time = 0

    relogio = pygame.time.Clock()
    blink_timer = 0.0
    blink_on = True
    
    print("Iniciando Jogo Educacional Modernizado...")

    while True:
        tempo = pygame.time.get_ticks()
        dt = relogio.tick(60) / 1000.0
        
        blink_timer += dt
        if blink_timer >= 0.5:
            blink_timer = 0.0
            blink_on = not blink_on
            
        if feedback and tempo - feedback_time > 3000:
            feedback = ""

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    pygame.quit(); sys.exit()
                elif evento.key == pygame.K_RETURN and resposta_usuario.strip():
                    try:
                        if int(resposta_usuario) == resposta_correta:
                            pontuacao += 10 * nivel
                            acertos += 1
                            feedback = f"✔ CORRETO! +{10*nivel}"
                            feedback_cor = VERDE_SUCESSO
                            feedback_time = tempo
                            
                            # Efeitos de particulas a partir da caixa de texto
                            for _ in range(20):
                                criar_particula(LARGURA//2 - 100, ALTURA//2 + 50, ACCENT_COLOR)
                                
                            if acertos >= 3 and nivel < 3:
                                nivel += 1
                                acertos = 0
                                feedback = f"🌟 NÍVEL {nivel} DESBLOQUEADO!"
                                for _ in range(40):
                                    criar_particula(LARGURA//2, ALTURA//2, COR_SECUNDARIA)
                        else:
                            feedback = f"✘ Ups! Era {resposta_correta}"
                            feedback_cor = VERMELHO_ERRO
                            feedback_time = tempo
                            acertos = 0
                    except ValueError:
                        feedback = "Digite números!"
                        feedback_cor = VERMELHO_ERRO
                        feedback_time = tempo
                        
                    resposta_usuario = ""
                    questao, resposta_correta = gerar_questao(nivel)
                elif evento.key == pygame.K_BACKSPACE:
                    resposta_usuario = resposta_usuario[:-1]
                else:
                    if evento.unicode.isdigit() and len(resposta_usuario) < 5:
                        resposta_usuario += evento.unicode

        desenhar_tela(questao, resposta_usuario, feedback, feedback_cor, pontuacao, nivel, acertos, blink_on, tempo)

if __name__ == "__main__":
    main()