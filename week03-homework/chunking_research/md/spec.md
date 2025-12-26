# [@SysLog](file:///D:/framework_workspace/sinosoft-framework-basecore/src/main/java/com/sinosoft/springbootplus/log4j2/annotation/SysLog.java#L17-L17) 注解使用规范文档

## 1. 概述

[@SysLog](file:///D:/framework_workspace/sinosoft-framework-basecore/src/main/java/com/sinosoft/springbootplus/log4j2/annotation/SysLog.java#L17-L17) 是用于记录系统审计日志的注解，主要应用于 Controller 层的方法上，通过 AOP 切面自动记录操作日志。本文档旨在规范该注解的使用方式，确保审计日志的一致性和完整性。


## 2. Value 值规范要求

### 2.1 格式规范
| 模版                         | 示例                                       |
|----------------------------|------------------------------------------|
| 添加/暂存{业务主体}信息/记录			        | 例：添加用户基本信息， 添加用户维护记录                     |
| 删除/注销/下线/停用/清理{业务主体}信息/记录	 | 例：删除用户基本信息，删除用户维护记录，特例：删除菜单、角色菜单，岗位菜单信息。 |
| 导入{业务主体}信息/记录			           | 例：导入菜单信息，导入操作记录	                         |
| 修改/暂停{业务主体}信息/记录			        | 例：修改用户信息                                 |
| 导出{业务主体}信息/记录			           | 例：导出机构数据操作记录，                            |
| 获取{业务主体}详情/列表/树			         | 例：获取用户个人信息详情，获取注册项目主承销商待办列表	             |
| 校验{规则信息}					              | 例：校验机构主数据是否在流程中	                         |
| 提交/撤回{业务动作}				            | 例：提交机构数据变更申请                             |
| 审核{业务主体}					              | 例：审核结构数据变更                               |
| 下载{XXX}模版/材料				           | 例：下载XXX导入模版，（下载和导出区别为，下载是静态文件，导出为动态生成文件） |
### 2.2 详细示例
```
// 新增操作
@SysLog(value = "添加用户基本信息", type = LogTypeEnum.INSERT)

// 删除操作
@SysLog(value = "删除用户基本信息", type = LogTypeEnum.DELETE)

// 特殊情况
@SysLog(value = "删除菜单信息", type = LogTypeEnum.DELETE)

// 导入操作
@SysLog(value = "导入菜单信息", type = LogTypeEnum.UPLOAD)

// 修改操作
@SysLog(value = "修改用户信息", type = LogTypeEnum.UPDATE)

// 导出操作
@SysLog(value = "导出机构数据操作记录", type = LogTypeEnum.DOWNLOAD)

// 查询操作
@SysLog(value = "获取用户个人信息详情", type = LogTypeEnum.SEARCH)

// 校验操作
@SysLog(value = "校验机构主数据是否在流程中", type = LogTypeEnum.SEARCH)

// 流程操作
@SysLog(value = "提交机构数据变更申请", type = LogTypeEnum.UPDATE)

// 审批操作
@SysLog(value = "审核结构数据变更", type = LogTypeEnum.UPDATE)

// 文件下载
@SysLog(value = "下载用户导入模板", type = LogTypeEnum.DOWNLOAD)
```

## 3. 资源标识和附加元数据

在使用 [@SysLog](file:///D:/framework_workspace/sinosoft-framework-basecore/src/main/java/com/sinosoft/springbootplus/log4j2/annotation/SysLog.java#L17-L17) 注解记录基本的操作日志之外，我们还需要记录更详细的信息，包括操作涉及的具体业务对象（资源标识）以及操作相关的额外信息（附加元数据）。这需要我们在业务代码中主动调用 [SysLogAppender](file:///D:/framework_workspace/sinosoft-framework-basecore/src/main/java/com/sinosoft/springbootplus/log4j2/SysLogAppender.java#L15-L40) 工具类的相应方法。

### 3.1 资源标识 - 标记操作的是哪个具体对象

当我们执行某个操作时，通常会针对某个具体的业务对象，比如某个用户、某条订单等。我们需要通过 [setResource] 方法来标记这个具体的业务对象。

```java
public static void setResource(@NonNull String resName, @Nullable String resId);
```

参数说明：
- `resName`：资源的类型名称，比如"用户编码"、"机构编码"、"操作员编号"等，用于描述[resId]代表什么，应与[@SysLog]注解[value]属性中的业务主体保持一致
- `resId`：资源的具体标识符，比如具体的用户编码值"CZY001"、机构编码"ORG001"等，是实际的业务标识（可以为空）
> **注意：resId尽量使用业务对象唯一值，比如用户编码，机构编码，注册通知书名称等，没有业务唯一值时，可以使用业务对象ID值**


为什么要设置资源标识？
- 当我们查看日志时，能够清楚地知道这次操作具体影响了哪个业务对象
- 便于后续进行日志分析、问题排查和安全审计

需要注意的是，[resName](file:///D:/framework_workspace/sinosoft-framework-basecore/src/main/java/com/sinosoft/springbootplus/log4j2/SysLogAppender.java#L32-L32)是用来描述[resId](file:///D:/framework_workspace/sinosoft-framework-basecore/src/main/java/com/sinosoft/springbootplus/log4j2/SysLogAppender.java#L33-L33)的含义的。例如，如果操作的是用户相关的数据，那么[resName](file:///D:/framework_workspace/sinosoft-framework-basecore/src/main/java/com/sinosoft/springbootplus/log4j2/SysLogAppender.java#L32-L32)应该是"用户编码"，而[resId](file:///D:/framework_workspace/sinosoft-framework-basecore/src/main/java/com/sinosoft/springbootplus/log4j2/SysLogAppender.java#L33-L33)则是具体的用户编值如"CZY001"。

### 样例

| 组件                 | 操作描述                                     | resName （资源标识名称） | resId   （具体资源标识）                 |
|--------------------|------------------------------------------|------------------|----------------------------------|
| 用户中心             | 添加机构信息                                   | 	机构编码	           | 具体编码值，如：org001                   |
| 注册                 | 提交注册项目                                   | 注册报告名称           | 具体报告名称，如：关于XXX企业2025年第一期短期融资券XXX |
| 注册			        | 提交N类投资人名单                                | 名单批次号            | 具体批次号，如：2025001                  |
| 用户			         | 认领待审核申请                                  | 申请ID             | 一个或者多个申请ID，多个用逗号隔开               |

```java
// 示例：修改用户信息
@SysLog(value = "修改用户信息", type = LogTypeEnum.UPDATE)
@PostMapping("/updateUser")
public ApiResult updateUser(@RequestBody User user) {
    // 这个方法建议在controller层调用，当controller层，没有相关内容时，可以在Service层，domian层，resposetory层调用，
    // resName是"用户编码"，表示resId的含义；resId是具体的用户编码值
    SysLogAppender.setResource("用户编码", user.getUserCode());
            
    return ApiResult.ok();
}
```
### 3.2 附加元数据 - 补充操作的更多细节

有些时候，仅记录操作类型和资源标识还不够，我们还需要记录一些额外的重要信息。这时就可以使用 [setExtend](file:///D:/framework_workspace/sinosoft-framework-basecore/src/main/java/com/sinosoft/springbootplus/log4j2/SysLogAppender.java#L22-L25) 方法来添加这些补充信息。

```java
public static void setExtend(@NonNull String extend);
```

参数说明：
- `extend`：一段描述性的文本，用来记录你想补充的任何信息

什么时候需要使用附加元数据？
- 当操作涉及到重要的额外信息时
- 当需要记录操作的关键参数或结果时
- 当有助于问题排查和审计追踪时

举个例子：
当我们导入文件时，除了记录"导入机构信息"这个操作外，还希望记录文件名和文件大小：

```java
// 示例：导入机构数据
@SysLog(value = "导入机构信息", type = LogTypeEnum.UPLOAD)
@PostMapping("/importOrganization")
public ApiResult importOrganization(MultipartFile file) {
    // 记录文件相关的重要信息
    SysLogAppender.setExtend("文件名:" + file.getOriginalFilename() + ",大小:" + file.getSize() + "字节");
    
    // 执行具体的业务逻辑
    organizationService.importOrganizations(file);
    
    return ApiResult.ok();
}
```

这样在日志中不仅能看到"谁导入了机构信息"，还能看到"导入的是哪个文件，文件有多大"。


## 4. 注意事项

1. **必须填写 [value](file:///D:/framework_workspace/sinosoft-framework-basecore/src/main/java/com/sinosoft/springbootplus/shiro/appid/entity/LoginAppIdEntity.java#L26-L26) 值**：每个使用 [@SysLog](file:///D:/framework_workspace/sinosoft-framework-basecore/src/main/java/com/sinosoft/springbootplus/log4j2/annotation/SysLog.java#L17-L17) 的方法都必须明确填写 [value](file:///D:/framework_workspace/sinosoft-framework-basecore/src/main/java/com/sinosoft/springbootplus/shiro/appid/entity/LoginAppIdEntity.java#L26-L26) 值，且需符合规范要求。

2. **合理选择日志类型**：根据操作的实际性质选择正确的 [LogTypeEnum](file:///D:/framework_workspace/sinosoft-framework-basecore/src/main/java/com/sinosoft/springbootplus/log4j2/enums/LogTypeEnum.java#L16-L46) 类型。

2. **及时设置资源标识**：在业务处理前尽早调用 `SysLogAppender.setResource()` 方法，确保日志能准确关联到具体业务实体。

3. **适当使用附加元数据**：对于需要记录额外信息的操作，使用 `SysLogAppender.setExtend()` 方法补充相关信息。

4. **避免敏感信息泄露**：在设置附加元数据时，注意不要包含密码、密钥等敏感信息。


