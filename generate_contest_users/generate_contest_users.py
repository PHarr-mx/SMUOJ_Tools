#!/usr/bin/env python3
"""
SMUOJ 现场赛批量用户生成工具
版本: 1.0.0
作者: SMUOJ_Tools 团队
日期: 2025-01-15

功能: 根据报名表和场地配置批量生成Hydro用户账号
"""

import csv
import yaml
import secrets
import string
import json
import pandas as pd
import sys
import os
import argparse
from pathlib import Path
from typing import List, Dict, Tuple, Optional, Set
from dataclasses import dataclass, field
from enum import Enum
import logging
from datetime import datetime


# ==================== 日志配置 ====================
def setup_logging(log_file: str = "user_generation.log"):
    """配置日志系统"""
    log_format = "%(asctime)s - %(levelname)s - %(message)s"
    date_format = "%Y-%m-%d %H:%M:%S"

    logging.basicConfig(
        level=logging.INFO,
        format=log_format,
        datefmt=date_format,
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            logging.StreamHandler(sys.stdout)
        ]
    )
    return logging.getLogger(__name__)


logger = setup_logging()


# ==================== 数据模型 ====================
class UserType(Enum):
    """用户类型枚举"""
    INTERNAL = "校内"
    EXTERNAL = "校外"


@dataclass
class Venue:
    """场地信息类"""
    name: str
    capacity: int
    current_seat: int = 0
    assigned_participants: List['Participant'] = field(default_factory=list)

    def has_capacity(self) -> bool:
        """检查场地是否还有空位"""
        return self.current_seat < self.capacity

    def assign_seat(self, participant: 'Participant') -> int:
        """分配座位号"""
        if not self.has_capacity():
            raise ValueError(f"场地 {self.name} 已满")

        self.current_seat += 1
        seat_number = self.current_seat
        participant.venue = self.name
        participant.seat_number = seat_number
        self.assigned_participants.append(participant)

        return seat_number


@dataclass
class Participant:
    """参赛者信息类"""
    name: str
    school: str
    student_id: str
    is_internal: bool

    # 分配后填充的字段
    venue: Optional[str] = None
    seat_number: Optional[int] = None

    # 生成后填充的字段
    email: Optional[str] = None
    username: Optional[str] = None
    password: Optional[str] = None

    @property
    def user_type(self) -> UserType:
        """获取用户类型"""
        return UserType.INTERNAL if self.is_internal else UserType.EXTERNAL

    @property
    def display_name(self) -> str:
        """获取显示名称（根据校内外格式不同）"""
        if self.is_internal:
            return self.name
        else:
            return f"{self.name}（打星）"  # 全角括号


# ==================== 核心生成器类 ====================
class ContestUserGenerator:
    """比赛用户生成器核心类"""

    def __init__(self, contest_prefix: str = ""):
        """
        初始化生成器

        Args:
            contest_prefix: 比赛前缀，用于生成用户名和邮箱
        """
        self.contest_prefix = contest_prefix
        self.venues: List[Venue] = []
        self.participants: List[Participant] = []

        # 唯一性检查集合
        self.generated_emails: Set[str] = set()
        self.generated_passwords: Set[str] = set()
        self.generated_external_ids: Set[str] = set()

        logger.info(f"初始化比赛用户生成器，比赛前缀: {contest_prefix}")

    # ========== 输入文件加载 ==========
    def load_venue_config(self, config_path: str) -> None:
        """
        加载场地配置文件

        Args:
            config_path: YAML配置文件路径

        Raises:
            FileNotFoundError: 文件不存在
            yaml.YAMLError: YAML解析错误
            KeyError: 缺少必要字段
        """
        try:
            logger.info(f"正在加载场地配置文件: {config_path}")

            if not Path(config_path).exists():
                raise FileNotFoundError(f"配置文件不存在: {config_path}")

            with open(config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)

            # 解析比赛前缀
            self.contest_prefix = config.get('contest_prefix', '')
            if not self.contest_prefix:
                logger.warning("配置文件未指定contest_prefix，使用默认值")

            # 解析场地信息
            venues_data = config.get('venues', [])
            if not venues_data:
                raise ValueError("配置文件未定义任何场地")

            for venue_data in venues_data:
                if 'name' not in venue_data or 'capacity' not in venue_data:
                    raise ValueError("场地配置缺少必要字段: name或capacity")

                venue = Venue(
                    name=str(venue_data['name']).strip(),
                    capacity=int(venue_data['capacity'])
                )
                self.venues.append(venue)

            total_capacity = self.get_total_capacity()
            logger.info(f"成功加载 {len(self.venues)} 个场地，总容量: {total_capacity}")
            for venue in self.venues:
                logger.info(f"  - {venue.name}: 容量 {venue.capacity}")

        except yaml.YAMLError as e:
            logger.error(f"YAML解析错误: {e}")
            raise
        except Exception as e:
            logger.error(f"加载场地配置失败: {e}")
            raise

    def load_registrations(self, csv_path: str) -> None:
        """
        加载参赛者报名表

        Args:
            csv_path: CSV文件路径

        Raises:
            FileNotFoundError: 文件不存在
            pd.errors.EmptyDataError: 文件为空
            ValueError: 数据格式错误
        """
        try:
            logger.info(f"正在加载报名表: {csv_path}")

            if not Path(csv_path).exists():
                raise FileNotFoundError(f"报名表不存在: {csv_path}")

            # 使用pandas读取CSV，自动处理编码和格式
            df = pd.read_csv(csv_path, encoding='utf-8')

            if df.empty:
                raise ValueError("报名表为空")

            # 验证必要列是否存在
            required_columns = ['name', 'school', 'student_id', 'is_internal']
            missing_columns = [col for col in required_columns if col not in df.columns]
            if missing_columns:
                raise ValueError(f"报名表缺少必要列: {missing_columns}")

            # 清理数据并创建Participant对象
            self.participants = []
            internal_count = 0
            external_count = 0

            for index, row in df.iterrows():
                # 处理姓名（去除首尾空格）
                name = str(row['name']).strip()
                if not name:
                    logger.warning(f"第{index + 2}行: 姓名为空，已跳过")
                    continue

                # 处理学校信息
                school = str(row['school']).strip()

                # 处理学号
                student_id = str(row['student_id']).strip() if pd.notna(row['student_id']) else ''

                # 处理是否校内（支持多种格式）
                is_internal_raw = row['is_internal']
                if isinstance(is_internal_raw, bool):
                    is_internal = is_internal_raw
                elif isinstance(is_internal_raw, str):
                    is_internal = is_internal_raw.lower() in ['true', '1', 'yes', '是', '校内']
                elif isinstance(is_internal_raw, (int, float)):
                    is_internal = bool(is_internal_raw)
                else:
                    logger.warning(f"第{index + 2}行: is_internal格式错误，默认设为False")
                    is_internal = False

                # 创建参赛者对象
                participant = Participant(
                    name=name,
                    school=school,
                    student_id=student_id,
                    is_internal=is_internal
                )

                self.participants.append(participant)

                # 统计校内外人数
                if is_internal:
                    internal_count += 1
                else:
                    external_count += 1

            logger.info(f"成功加载 {len(self.participants)} 名参赛者")
            logger.info(f"  校内: {internal_count} 人")
            logger.info(f"  校外: {external_count} 人")

        except pd.errors.EmptyDataError:
            logger.error("报名表文件为空")
            raise
        except Exception as e:
            logger.error(f"加载报名表失败: {e}")
            raise

    # ========== 验证与检查 ==========
    def get_total_capacity(self) -> int:
        """计算所有场地的总容量"""
        return sum(venue.capacity for venue in self.venues)

    def validate_capacity(self) -> None:
        """验证报名人数是否超过总容量"""
        total_capacity = self.get_total_capacity()
        total_participants = len(self.participants)

        logger.info(f"验证容量: 参赛者{total_participants}人 / 总容量{total_capacity}")

        if total_participants > total_capacity:
            error_msg = (f"报名人数({total_participants})超过总容量({total_capacity})，"
                         f"缺少 {total_participants - total_capacity} 个座位")
            logger.error(error_msg)
            raise ValueError(error_msg)

        logger.info("容量验证通过")

    # ========== 座位分配算法 ==========
    def assign_seats(self, grouping_mode: str = "original") -> None:
        """
        分配座位

        Args:
            grouping_mode: 分组模式
                - "original": 保持原顺序
                - "internal_first": 校内优先
                - "external_first": 校外优先
        """
        logger.info(f"开始分配座位，分组模式: {grouping_mode}")

        # 根据分组模式排序
        participants_to_assign = self.participants.copy()

        if grouping_mode == "internal_first":
            # 校内学生在前
            participants_to_assign.sort(key=lambda p: not p.is_internal)
        elif grouping_mode == "external_first":
            # 校外学生在前
            participants_to_assign.sort(key=lambda p: p.is_internal)
        # "original" 保持原顺序

        # 分配座位
        participant_index = 0
        total_assigned = 0

        for venue in self.venues:
            logger.debug(f"分配场地: {venue.name}")

            while venue.has_capacity() and participant_index < len(participants_to_assign):
                participant = participants_to_assign[participant_index]
                seat_number = venue.assign_seat(participant)

                logger.debug(f"  {participant.name} -> {venue.name}-{seat_number:02d}")

                participant_index += 1
                total_assigned += 1

            if participant_index >= len(participants_to_assign):
                break

        logger.info(f"座位分配完成，共分配 {total_assigned} 个座位")

        # 更新原始participants列表的分配信息
        self._sync_assignment(participants_to_assign)

    def _sync_assignment(self, sorted_participants: List[Participant]) -> None:
        """同步座位分配信息到原始列表"""
        # 创建映射：姓名 -> 分配信息
        assignment_map = {}
        for p in sorted_participants:
            if p.venue and p.seat_number:
                assignment_map[p.name] = (p.venue, p.seat_number)

        # 更新原始列表
        for original_p in self.participants:
            if original_p.name in assignment_map:
                venue_name, seat_num = assignment_map[original_p.name]
                original_p.venue = venue_name
                original_p.seat_number = seat_num

    # ========== 生成唯一标识符 ==========
    def _generate_unique_random_string(
            self,
            length: int,
            charset: str,
            existing_set: Set[str]
    ) -> str:
        """生成指定长度的唯一随机字符串"""
        max_attempts = 1000  # 防止无限循环
        for _ in range(max_attempts):
            random_str = ''.join(secrets.choice(charset) for _ in range(length))
            if random_str not in existing_set:
                existing_set.add(random_str)
                return random_str

        raise RuntimeError(f"无法在 {max_attempts} 次尝试内生成唯一字符串")

    def generate_random_email(self) -> str:
        """生成唯一的8位数字邮箱"""
        random_digits = self._generate_unique_random_string(
            length=8,
            charset=string.digits,
            existing_set=self.generated_emails
        )
        email = f"{random_digits}@{self.contest_prefix}.com"
        logger.debug(f"生成邮箱: {email}")
        return email

    def generate_strong_password(self) -> str:
        """生成8位强密码（大小写字母+数字）"""
        # 确保至少包含一个大写字母、一个小写字母和一个数字
        while True:
            password = self._generate_unique_random_string(
                length=8,
                charset=string.ascii_letters + string.digits,
                existing_set=self.generated_passwords
            )

            # 检查密码强度
            has_upper = any(c.isupper() for c in password)
            has_lower = any(c.islower() for c in password)
            has_digit = any(c.isdigit() for c in password)

            if has_upper and has_lower and has_digit:
                logger.debug(f"生成密码: {password}")
                return password

    def generate_external_student_id(self) -> str:
        """为校外学生生成8位随机学号"""
        return self._generate_unique_random_string(
            length=8,
            charset=string.digits,
            existing_set=self.generated_external_ids
        )

    # ========== 用户信息生成 ==========
    def generate_user_info(self, participant: Participant) -> Dict:
        """
        生成user_info JSON数据

        Args:
            participant: 参赛者对象

        Returns:
            user_info字典
        """
        # 确定学号
        if participant.is_internal:
            student_id = participant.student_id
            if not student_id:
                logger.warning(f"校内学生 {participant.name} 学号为空")
        else:
            student_id = self.generate_external_student_id()

        user_info = {
            "group": participant.venue,
            "studentId": student_id,
            "school": participant.school
        }

        logger.debug(f"生成user_info: {participant.name} -> {user_info}")
        return user_info

    def generate_all_users(self) -> None:
        """为所有参赛者生成完整的用户信息"""
        logger.info("开始生成用户信息...")

        for i, participant in enumerate(self.participants, 1):
            try:
                # 生成邮箱
                participant.email = self.generate_random_email()

                # 生成用户名
                seat_str = str(participant.seat_number).zfill(2)
                participant.username = f"{self.contest_prefix}-{participant.venue}-{seat_str}"

                # 生成密码
                participant.password = self.generate_strong_password()

                logger.debug(f"生成用户 {i}/{len(self.participants)}: {participant.username}")

            except Exception as e:
                logger.error(f"生成用户信息失败: {participant.name}, 错误: {e}")
                raise

        logger.info("用户信息生成完成")

    # ========== 输出文件生成 ==========
    def export_hydro_users(self, output_path: str) -> None:
        """
        导出Hydro用户文件（TSV格式）

        Args:
            output_path: 输出文件路径
        """
        logger.info(f"正在导出Hydro用户文件到: {output_path}")

        try:
            with open(output_path, 'w', newline='', encoding='utf-8') as f:
                # 使用csv.writer，指定分隔符为Tab
                writer = csv.writer(f, delimiter='\t')

                # 可选：写入列标题（根据Hydro要求，可以不写）
                # writer.writerow(['email', 'username', 'password', 'display_name', 'user_info'])

                for participant in self.participants:
                    if not all([participant.email, participant.username, participant.password]):
                        logger.warning(f"用户信息不完整: {participant.name}")
                        continue

                    # 生成user_info JSON
                    user_info = self.generate_user_info(participant)
                    user_info_json = json.dumps(user_info, ensure_ascii=False)

                    # 写入一行数据
                    writer.writerow([
                        participant.email,
                        participant.username,
                        participant.password,
                        participant.display_name,
                        user_info_json
                    ])

            logger.info(f"成功导出 {len(self.participants)} 个用户到 {output_path}")

        except Exception as e:
            logger.error(f"导出Hydro用户文件失败: {e}")
            raise

    def export_seating_plan(self, output_path: str) -> None:
        """
        导出座位表（CSV格式）

        Args:
            output_path: 输出文件路径
        """
        logger.info(f"正在导出座位表到: {output_path}")

        try:
            seating_data = []

            for participant in self.participants:
                seating_data.append({
                    '序号': len(seating_data) + 1,
                    '姓名': participant.name,
                    '学校/班级': participant.school,
                    '场地': participant.venue,
                    '座号': participant.seat_number,
                    '类型': participant.user_type.value
                })

            df = pd.DataFrame(seating_data)

            # 按场地和座号排序
            if '场地' in df.columns and '座号' in df.columns:
                df = df.sort_values(['场地', '座号'])

            # 保存为CSV，使用utf-8-sig编码以兼容Excel
            df.to_csv(output_path, index=False, encoding='utf-8-sig')

            logger.info(f"座位表导出完成，共 {len(seating_data)} 个座位")

        except Exception as e:
            logger.error(f"导出座位表失败: {e}")
            raise

    def export_statistics(self, output_path: str) -> None:
        """导出统计信息"""
        logger.info(f"正在导出统计信息到: {output_path}")

        try:
            stats = {
                "生成时间": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "比赛前缀": self.contest_prefix,
                "参赛总人数": len(self.participants),
                "校内人数": sum(1 for p in self.participants if p.is_internal),
                "校外人数": sum(1 for p in self.participants if not p.is_internal),
                "使用场地数": len(self.venues),
                "场地使用情况": {}
            }

            # 场地使用统计
            for venue in self.venues:
                stats["场地使用情况"][venue.name] = {
                    "总容量": venue.capacity,
                    "已使用": venue.current_seat,
                    "剩余": venue.capacity - venue.current_seat,
                    "使用率": f"{(venue.current_seat / venue.capacity * 100):.1f}%"
                }

            # 保存为JSON文件
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(stats, f, ensure_ascii=False, indent=2)

            logger.info(f"统计信息导出完成: {output_path}")

        except Exception as e:
            logger.error(f"导出统计信息失败: {e}")

    # ========== 报表与统计 ==========
    def print_summary(self) -> None:
        """打印生成结果摘要"""
        print("\n" + "=" * 60)
        print("SMUOJ 现场赛用户生成工具 - 生成结果摘要")
        print("=" * 60)

        print(f"\n📊 基本统计:")
        print(f"  比赛前缀: {self.contest_prefix}")
        print(f"  参赛总人数: {len(self.participants)}")

        internal_count = sum(1 for p in self.participants if p.is_internal)
        external_count = len(self.participants) - internal_count
        print(f"  校内学生: {internal_count} 人")
        print(f"  校外学生: {external_count} 人")

        print(f"\n📍 场地使用情况:")
        for venue in self.venues:
            usage_rate = venue.current_seat / venue.capacity * 100
            print(f"  {venue.name}: {venue.current_seat}/{venue.capacity} ({usage_rate:.1f}%)")

        print(f"\n👥 用户示例（前5个）:")
        for i, participant in enumerate(self.participants[:5], 1):
            user_type = "校内" if participant.is_internal else "校外(打星)"
            print(f"  {i}. {participant.username}")
            print(f"     姓名: {participant.display_name} ({user_type})")
            print(f"     邮箱: {participant.email}")
            print(f"     密码: {participant.password}")
            print()

        print("=" * 60)
        print("✅ 生成完成！请检查输出文件。")
        print("=" * 60)


# ==================== 命令行接口 ====================
def parse_arguments():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(
        description='SMUOJ现场赛批量用户生成工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  %(prog)s                                # 使用默认配置
  %(prog)s -r 报名表.csv -c 配置.yaml     # 指定输入文件
  %(prog)s -o 输出文件.tsv -s 座位表.csv  # 指定输出文件
  %(prog)s --grouping internal_first      # 校内优先分配座位
        """
    )

    parser.add_argument(
        '--registrations', '-r',
        default='registrations.csv',
        help='报名表文件路径 (默认: registrations.csv)'
    )

    parser.add_argument(
        '--config', '-c',
        default='venue_config.yaml',
        help='场地配置文件路径 (默认: venue_config.yaml)'
    )

    parser.add_argument(
        '--output', '-o',
        default='hydro_users.tsv',
        help='Hydro用户输出文件路径 (默认: hydro_users.tsv)'
    )

    parser.add_argument(
        '--seating-plan', '-s',
        default='seating_plan.csv',
        help='座位表输出文件路径 (默认: seating_plan.csv)'
    )

    parser.add_argument(
        '--statistics', '-t',
        default='generation_stats.json',
        help='统计信息输出文件路径 (默认: generation_stats.json)'
    )

    parser.add_argument(
        '--grouping',
        choices=['original', 'internal_first', 'external_first'],
        default='original',
        help='座位分配分组模式 (默认: original)'
    )

    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='显示详细日志信息'
    )

    parser.add_argument(
        '--test',
        action='store_true',
        help='测试模式，生成示例数据而不使用真实文件'
    )

    return parser.parse_args()


def create_sample_files():
    """创建示例文件用于测试"""
    logger.info("测试模式：创建示例文件...")

    # 创建示例报名表
    sample_registrations = [
        ["name", "school", "student_id", "is_internal"],
        ["张三", "计算机科学与技术2101", "20210001", "true"],
        ["李四", "软件工程2102", "20210002", "true"],
        ["王五", "成都信息工程大学", "", "false"],
        ["赵六", "西南交通大学", "00000000", "false"],
        ["钱七", "网络工程2103", "20210003", "true"],
        ["孙八", "四川大学", "", "false"],
        ["周九", "数据科学与大数据2101", "20210004", "true"],
        ["吴十", "西南民族大学", "", "true"]
    ]

    with open('registrations.csv', 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerows(sample_registrations)

    # 创建示例场地配置
    sample_config = {
        'contest_prefix': '2025smupc',
        'venues': [
            {'name': 'bs330', 'capacity': 5},
            {'name': 'bs420', 'capacity': 3}
        ]
    }

    with open('venue_config.yaml', 'w', encoding='utf-8') as f:
        yaml.dump(sample_config, f, allow_unicode=True, default_flow_style=False)

    logger.info("示例文件创建完成")


def main():
    """主函数"""
    args = parse_arguments()

    # 设置日志级别
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    logger.info("=" * 60)
    logger.info("SMUOJ 现场赛批量用户生成工具")
    logger.info(f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("=" * 60)

    try:
        # 测试模式：创建示例文件
        if args.test:
            create_sample_files()
            logger.info("测试模式：使用示例文件运行")

        # 初始化生成器
        generator = ContestUserGenerator()

        # 步骤1: 加载场地配置
        logger.info("\n📁 步骤1: 加载场地配置文件")
        generator.load_venue_config(args.config)

        # 步骤2: 加载报名表
        logger.info("\n📄 步骤2: 加载参赛者报名表")
        generator.load_registrations(args.registrations)

        # 步骤3: 验证容量
        logger.info("\n✅ 步骤3: 验证容量")
        generator.validate_capacity()

        # 步骤4: 分配座位
        logger.info(f"\n💺 步骤4: 分配座位 (模式: {args.grouping})")
        generator.assign_seats(args.grouping)

        # 步骤5: 生成用户信息
        logger.info("\n🔑 步骤5: 生成用户信息")
        generator.generate_all_users()

        # 步骤6: 导出文件
        logger.info("\n💾 步骤6: 导出文件")

        # 导出Hydro用户文件
        generator.export_hydro_users(args.output)

        # 导出座位表
        generator.export_seating_plan(args.seating_plan)

        # 导出统计信息
        generator.export_statistics(args.statistics)

        # 步骤7: 显示摘要
        logger.info("\n📋 步骤7: 生成完成")
        generator.print_summary()

        logger.info(f"\n🎉 所有任务完成!")
        logger.info(f"  用户文件: {args.output}")
        logger.info(f"  座位表: {args.seating_plan}")
        logger.info(f"  统计信息: {args.statistics}")

        return 0

    except FileNotFoundError as e:
        logger.error(f"文件未找到: {e}")
        return 1
    except ValueError as e:
        logger.error(f"数据验证错误: {e}")
        return 2
    except yaml.YAMLError as e:
        logger.error(f"YAML解析错误: {e}")
        return 3
    except Exception as e:
        logger.error(f"未知错误: {e}", exc_info=True)
        return 99
    finally:
        logger.info(f"\n结束时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info("=" * 60)


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)