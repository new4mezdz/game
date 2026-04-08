import copy


QUEST_DEFAULTS = {
    "laila_black_market": 0,
    "mia_lullaby": 0,
    "thomas_iron_cough": 0,
}


class QuestManager:
    def __init__(self):
        self.quest_states = dict(QUEST_DEFAULTS)
        self.flags = set()
        self.echoes = []
        self.poi_memory = set()

    def ensure_player_defaults(self, player):
        if not hasattr(player, "inventory") or not isinstance(player.inventory, dict):
            player.inventory = {"potion_hp_s": 3, "potion_mp_s": 2}
        if not hasattr(player, "gold"):
            player.gold = 100
        if not hasattr(player, "companions"):
            player.companions = []
        if not hasattr(player, "current_era"):
            player.current_era = "medieval"

    def to_save_data(self):
        return {
            "quest_states": dict(self.quest_states),
            "flags": sorted(self.flags),
            "echoes": list(self.echoes),
            "poi_memory": sorted(self.poi_memory),
        }

    def load_save_data(self, data):
        self.quest_states = dict(QUEST_DEFAULTS)
        self.quest_states.update(data.get("quest_states", {}))
        self.flags = set(data.get("flags", []))
        self.echoes = list(data.get("echoes", []))
        self.poi_memory = set(data.get("poi_memory", []))

    def add_echo(self, text):
        if text and text not in self.echoes:
            self.echoes.append(text)

    def add_flag(self, flag):
        if flag:
            self.flags.add(flag)

    def has_flag(self, flag):
        return flag in self.flags

    def mark_poi_visited(self, poi_id):
        if poi_id:
            self.poi_memory.add(poi_id)

    def get_echoes(self):
        return list(self.echoes)

    def get_intro_dialog(self):
        if self.has_flag("intro_seen"):
            return []
        self.add_flag("intro_seen")
        self.add_echo("钟声之后，王城里响起了一声不属于这个时代的枪响。")
        return [
            "你在石冠王城的广场醒来。",
            "第二声钟响落下时，声音却像一记枪鸣，整座城都轻轻颤了一下。",
            "抬头时，你看见一片不该属于中世纪天空的飞船残影。",
            "和城里人谈谈吧。也许有人知道这道伤口是从什么时候开始张开的。",
        ]

    def get_npcs_for_era(self, era, base_npcs):
        npcs = copy.deepcopy(base_npcs)
        if era == "medieval" and self.quest_states["mia_lullaby"] >= 4:
            npcs = [npc for npc in npcs if npc.get("name") != "居民 米娅"]
        return npcs

    def get_pois_for_era(self, era):
        quest = self.quest_states
        pois = []

        if era == "ancient":
            if quest["laila_black_market"] == 1 and "ancient_burned_crate" not in self.poi_memory:
                pois.append(self._poi(
                    "ancient_burned_crate",
                    "烧穿的货箱",
                    30,
                    17,
                    "调查",
                    (225, 150, 90),
                ))
            if quest["mia_lullaby"] == 1 and "ancient_stone_doll" not in self.poi_memory:
                pois.append(self._poi(
                    "ancient_stone_doll",
                    "石偶",
                    15,
                    10,
                    "触碰",
                    (180, 200, 210),
                ))
            if quest["thomas_iron_cough"] == 4 and "ancient_ash_pyre" not in self.poi_memory:
                pois.append(self._poi(
                    "ancient_ash_pyre",
                    "灰烬火堆",
                    34,
                    24,
                    "翻找",
                    (255, 120, 70),
                ))

        if era == "steampunk":
            if quest["laila_black_market"] == 3 and "steam_smuggler_invoice" not in self.poi_memory:
                pois.append(self._poi(
                    "steam_smuggler_invoice",
                    "铜箱账单",
                    23,
                    18,
                    "翻阅",
                    (200, 160, 80),
                ))
            if quest["thomas_iron_cough"] == 1 and "steam_rust_bandage" not in self.poi_memory:
                pois.append(self._poi(
                    "steam_rust_bandage",
                    "铁锈绷带",
                    9,
                    24,
                    "调查",
                    (170, 120, 90),
                ))

        if era == "cyberpunk":
            if quest["mia_lullaby"] == 3 and "cyber_signal_nursery" not in self.poi_memory:
                pois.append(self._poi(
                    "cyber_signal_nursery",
                    "信号育婴室",
                    30,
                    9,
                    "接入",
                    (90, 220, 255),
                ))
            if quest["thomas_iron_cough"] == 3 and "cyber_sterile_mask" not in self.poi_memory:
                pois.append(self._poi(
                    "cyber_sterile_mask",
                    "无菌面罩",
                    12,
                    22,
                    "调查",
                    (150, 245, 255),
                ))

        if era == "medieval":
            if quest["mia_lullaby"] >= 4 and "medieval_red_ribbon" not in self.poi_memory:
                pois.append(self._poi(
                    "medieval_red_ribbon",
                    "红色缎带",
                    12,
                    16,
                    "拾起",
                    (255, 100, 140),
                ))

        return pois

    def interact_npc(self, era, npc, player):
        self.ensure_player_defaults(player)
        name = npc.get("name", "")

        if name == "商人 莱拉":
            return self._interact_laila(player)
        if name == "居民 米娅":
            return self._interact_mia()
        if name == "居民 托马斯":
            return self._interact_thomas(player)
        if name == "神秘老者":
            return self._interact_elder()
        if name == "先知":
            return self._interact_prophet()
        if name == "酒馆老板":
            return self._interact_bartender()
        if name == "信息贩子":
            return self._interact_broker()

        if npc.get("role") == "merchant":
            return {"lines": npc.get("dialog", ["他只是沉默地看着你。"]), "action": "open_shop"}

        if npc.get("role") == "ally":
            companion_id = npc.get("companion_id")
            if companion_id and not self._has_companion(player, companion_id):
                lines = list(npc.get("dialog", [])) or ["他看着你，像是在等待一个决定。"]
                lines.append("他决定暂时与你并肩。")
                return {
                    "lines": lines,
                    "action": "recruit",
                    "companion_id": companion_id,
                }
            return {"lines": ["他已经在队伍里了。你能感到他也在留意那些错误时代的异响。"]}

        return {"lines": npc.get("dialog", ["对方什么也没说。"])}

    def interact_poi(self, era, poi_id, player):
        self.ensure_player_defaults(player)

        if poi_id == "ancient_burned_crate" and self.quest_states["laila_black_market"] == 1:
            self.mark_poi_visited(poi_id)
            self.quest_states["laila_black_market"] = 2
            self.add_echo("远古荒原的烧穿货箱上，还挂着莱拉用过的蓝蜡封印。")
            return {
                "lines": [
                    "木箱被烧得发黑，铁箍却像刚从枪膛里退出来一样发热。",
                    "箱角残留着一滴蓝色封蜡，和莱拉摊位上的印记一模一样。",
                    "箱子里只剩一枚写着编号的黄铜壳片。",
                ]
            }

        if poi_id == "ancient_stone_doll" and self.quest_states["mia_lullaby"] == 1:
            self.mark_poi_visited(poi_id)
            self.quest_states["mia_lullaby"] = 2
            self.add_echo("石偶胸口藏着童谣的第二句：灯会在地底醒来，像婴儿那样哭。")
            return {
                "lines": [
                    "石偶的腹腔里塞着一截陈旧布条。",
                    "上面歪歪扭扭写着童谣的第二句。",
                    "“灯会在地底醒来，像婴儿那样哭。”",
                ]
            }

        if poi_id == "steam_smuggler_invoice" and self.quest_states["laila_black_market"] == 3:
            self.mark_poi_visited(poi_id)
            self.quest_states["laila_black_market"] = 4
            self.add_echo("蒸汽都市的旧账单写着：编号弹壳与飞船碎片已转送给霓虹黑市。")
            return {
                "lines": [
                    "铜箱里压着一张被油污浸透的旧账单。",
                    "收货栏写着一串不该出现在这个时代的货名：编号弹壳、飞船整流片、裂缝碎盐。",
                    "终点写着一处霓虹街区的代号。",
                ]
            }

        if poi_id == "steam_rust_bandage" and self.quest_states["thomas_iron_cough"] == 1:
            self.mark_poi_visited(poi_id)
            self.quest_states["thomas_iron_cough"] = 2
            self.add_echo("工坊角落的铁锈绷带上，沾着和托马斯咳出的黑粉一样的颗粒。")
            return {
                "lines": [
                    "蒸汽管后面挂着一卷发硬的绷带。",
                    "绷带里嵌着细小黑粉，像被磨成尘的金属肺叶。",
                    "这味道和托马斯身上的咳血味一模一样。",
                ]
            }

        if poi_id == "cyber_signal_nursery" and self.quest_states["mia_lullaby"] == 3:
            self.mark_poi_visited(poi_id)
            self.quest_states["mia_lullaby"] = 4
            self.add_echo("霓虹废楼里循环着童谣的最后一句：孩子不要回头，门后没有春天。")
            return {
                "lines": [
                    "屏幕墙正循环播放一段被删改的育婴程序。",
                    "杂音里忽然挤出熟悉的童谣尾句。",
                    "“孩子不要回头，门后没有春天。”",
                ]
            }

        if poi_id == "cyber_sterile_mask" and self.quest_states["thomas_iron_cough"] == 3:
            self.mark_poi_visited(poi_id)
            self.quest_states["thomas_iron_cough"] = 4
            self.add_echo("无菌面罩的检测记录显示：托马斯体内的黑粉更像时代错件，而不是疾病。")
            return {
                "lines": [
                    "一只无菌面罩还连着旧检测端口。",
                    "屏幕上闪过一行记录：吸入物并非病菌，而是来自不同年代的金属残屑。",
                    "托马斯不是生病，他像是正在被别的时代替换。",
                ]
            }

        if poi_id == "ancient_ash_pyre" and self.quest_states["thomas_iron_cough"] == 4:
            self.mark_poi_visited(poi_id)
            self.quest_states["thomas_iron_cough"] = 5
            self.add_echo("远古火堆里埋着一枚肺形金属片，说明这种异化早在更古老的时代就出现过。")
            return {
                "lines": [
                    "灰烬下埋着一枚被烤得发白的金属片，形状像一枚残缺的肺。",
                    "旁边刻着一串几乎被磨平的祭祀符号。",
                    "这场铁咳，早在王城出现之前就已经流动过。",
                ]
            }

        if poi_id == "medieval_red_ribbon" and self.quest_states["mia_lullaby"] >= 4:
            self.mark_poi_visited(poi_id)
            self.quest_states["mia_lullaby"] = 5
            self.add_echo("米娅消失后只留下红色缎带和童谣余音，像有人提前从故事里把她撕走了。")
            return {
                "lines": [
                    "你在米娅原本站着的地方捡起一截红色缎带。",
                    "缎带还是温的，像刚从谁的指间滑落。",
                    "风里只剩那首童谣的尾音，可这里已经没有孩子了。",
                ]
            }

        return {"lines": ["这里只有一阵短暂的异响，暂时看不出更多东西。"]}

    def get_shop_bonus_stock(self, merchant_name, era):
        if merchant_name == "商人 莱拉" and self.quest_states["laila_black_market"] >= 6:
            return ["potion_hp_l", "potion_mp_m"]
        if merchant_name == "酒馆老板" and era == "steampunk":
            return ["potion_hp_m"]
        if merchant_name == "信息贩子" and era == "cyberpunk":
            return ["potion_mp_m"]
        return []

    def _poi(self, poi_id, label, tx, ty, prompt_label, color):
        return {
            "id": poi_id,
            "label": label,
            "tx": tx,
            "ty": ty,
            "prompt_label": prompt_label,
            "color": color,
        }

    def _has_companion(self, player, companion_id):
        for companion in getattr(player, "companions", []):
            if getattr(companion, "companion_id", None) == companion_id:
                return True
        return False

    def _interact_laila(self, player):
        stage = self.quest_states["laila_black_market"]
        if stage == 0:
            self.quest_states["laila_black_market"] = 1
            self.add_echo("莱拉压低声音说：最古老的荒原里，有一只被烧穿的货箱还挂着她的蓝蜡。")
            lines = [
                "莱拉先看了一眼你的口袋，再看了一眼你的眼睛。",
                "“你要是去过更古老的地方，替我留意一只烧穿的货箱。”",
                "“别打开它，只要看看封蜡还在不在。”",
            ]
        elif stage == 2:
            self.quest_states["laila_black_market"] = 3
            self.add_echo("莱拉承认她把一批古怪货物卖去了蒸汽都市，还劝你别往深处追。")
            lines = [
                "她一眼就认出了你带回来的壳片。",
                "“好吧，我以前确实经手过那批东西。”",
                "“最后一批货被转去了蒸汽都市的旧工坊，别问是谁收的。”",
            ]
        elif stage == 5:
            self.quest_states["laila_black_market"] = 6
            player.gold += 40
            self.add_echo("莱拉终于承认，她收集遗物不是为了发财，而是想喂饱一条正在进食的裂缝。")
            lines = [
                "莱拉盯着那串跨时代的线索，沉默了很久。",
                "“我在收这些遗物，不是为了卖高价，是为了让某条缝先吃饱，别让它来吃城里的人。”",
                "她把一袋金币和更稀有的补给推到你面前，像是在请求你暂时别把这件事说出去。",
            ]
        elif stage >= 6:
            lines = [
                "莱拉的笑容还是职业化的，但她摊位下面多了几瓶从前没有的高阶补剂。",
                "“你要是还愿意继续追，那就先活下来。”",
            ]
        else:
            lines = [
                "莱拉摆弄着货架上不该属于这个时代的金属零件。",
                "“货还是照卖，问题还是照烂。”",
            ]
        return {"lines": lines, "action": "open_shop"}

    def _interact_mia(self):
        stage = self.quest_states["mia_lullaby"]
        if stage == 0:
            self.quest_states["mia_lullaby"] = 1
            self.add_echo("米娅哼了童谣的第一句：铁鸟低飞时，不要数它掉下来的星。")
            lines = [
                "米娅抱着一只缝歪眼睛的布偶，抬头看了看你。",
                "她轻轻哼出一小句童谣：“铁鸟低飞时，不要数它掉下来的星。”",
                "她唱完就不肯继续了，只是望着天空发呆。",
            ]
        elif stage == 1:
            lines = [
                "米娅还在哼第一句，像是在等谁把剩下的部分带回来。",
            ]
        elif stage == 2:
            lines = [
                "米娅低头捏着布偶的手指。",
                "“我梦见石头娃娃在说话。”",
            ]
        elif stage == 3:
            lines = [
                "米娅忽然停下童谣，像是听见了别人听不见的电流声。",
            ]
        else:
            lines = [
                "这里只剩风声，没有人回答你。",
            ]
        return {"lines": lines}

    def _interact_thomas(self, player):
        stage = self.quest_states["thomas_iron_cough"]
        if stage == 0:
            self.quest_states["thomas_iron_cough"] = 1
            self.add_echo("托马斯的铁咳像带着工坊味，他说自己醒来时胸腔里总会多出一点黑粉。")
            lines = [
                "托马斯说话前先偏头咳了一阵。",
                "他掌心里落下来的不是血，而是极细的黑色金属粉。",
                "“我没去过工坊，可我胸口里每天都像多了一点铁。”",
            ]
        elif stage == 2:
            self.quest_states["thomas_iron_cough"] = 3
            self.add_echo("托马斯看见铁锈绷带后脸色发白，他记起梦里有人给他戴过一只冷得吓人的面罩。")
            lines = [
                "你把工坊里找到的铁锈绷带描述给他听。",
                "托马斯一下子安静下来。",
                "“我梦里见过差不多的东西……还有一只很冷的面罩，像要把人做成标本。”",
            ]
        elif stage == 5:
            self.quest_states["thomas_iron_cough"] = 6
            player.inventory["potion_hp_m"] = player.inventory.get("potion_hp_m", 0) + 2
            self.add_echo("托马斯终于接受自己不是患病，而是被时代错件缓慢替换；他把剩下的药都交给了你。")
            lines = [
                "托马斯看着你带回来的肺形金属片，像终于确认了什么。",
                "“原来不是病……只是有什么东西，一点点把我换掉了。”",
                "他把家里剩下的药剂塞给你，笑得很勉强，却比之前平静得多。",
            ]
        elif stage >= 6:
            lines = [
                "托马斯依旧偶尔咳嗽，但眼神没有先前那么害怕了。",
            ]
        else:
            lines = [
                "托马斯弯着腰，像是在压住胸口里的另一副金属肋骨。",
            ]
        return {"lines": lines}

    def _interact_elder(self):
        if self.quest_states["mia_lullaby"] >= 5:
            return {
                "lines": [
                    "老者摸着杖头那块蓝色晶体。",
                    "“有些孩子不是死了，而是被故事提前拿走了。”",
                ]
            }
        return {
            "lines": [
                "老者抬起眼皮，像早就认识你。",
                "“门不是门，那只是时代裂开的伤口。”",
                "“你若一直往里走，迟早会看见故事被吃掉的样子。”",
            ]
        }

    def _interact_prophet(self):
        if self.quest_states["mia_lullaby"] == 2:
            self.quest_states["mia_lullaby"] = 3
            self.add_echo("先知说童谣缺失的尾句藏在发光的育婴室里，那里连哭声都像电流。")
            return {
                "lines": [
                    "先知听完那两句童谣后，脸色微微变了。",
                    "“这首歌还有尾句，藏在会发光的育婴室里。”",
                    "“那地方不在这里，也不在现在。”",
                ]
            }
        return {
            "lines": [
                "先知仰头看着倒行的星轨，像在等某个时代先承认自己做错了事。",
            ]
        }

    def _interact_bartender(self):
        if self.quest_states["laila_black_market"] == 2:
            self.quest_states["laila_black_market"] = 3
            self.add_echo("酒馆老板说，有人把一只上锁铜箱藏进了工坊深处，里面全是会让年代出错的货。")
            return {
                "lines": [
                    "酒馆老板擦着杯子，像不经意地开了口。",
                    "“你说蓝蜡？最近只有一个女人问过这种东西。”",
                    "“她走后，工程区多了一只上锁的铜箱。”",
                ]
            }
        return {
            "lines": [
                "酒馆老板把杯子倒扣在桌上。",
                "“这里的人只会说自己看见了蒸汽，不会承认自己听见了哭声。”",
            ]
        }

    def _interact_broker(self):
        if self.quest_states["laila_black_market"] == 4:
            self.quest_states["laila_black_market"] = 5
            self.add_echo("信息贩子认出了那串货号，并说莱拉一直在收集能让裂缝安静一阵的残渣。")
            return {
                "lines": [
                    "信息贩子只看了一眼账单残角，就笑了。",
                    "“这批编号货我见过，最后都流回了王城那个商人手里。”",
                    "“她不是最大的买家，却是最固执的那个。”",
                ]
            }
        return {
            "lines": [
                "信息贩子敲了敲摊面，像是在催你带来更脏一点的秘密。",
            ]
        }
